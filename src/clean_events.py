"""Build the tidy benchmark event dataset: one row per earnings announcement.

Data cleaning only: linking I/B/E/S, Capital IQ and CRSP identifiers, event dates
(paper Eq. 5), sessions, reporting weeks and the early/late split. Each filter's event
counts are saved as a funnel table for the data-validation exhibits. Surprise in percent
of price, winsorizing and Fama-French industries are added when `build_events` is given
CRSP prices and an industry table (Part 1's pulls).
"""

from datetime import time
from pathlib import Path

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal

from pull_ciq_transcripts import load_transcript_events
from pull_ibes import load_ibes_quarterly
from pull_links import load_link_table
from settings import (
    FIRST_REPORTING_MONDAY,
    MARKET_CLOSE_ET,
    MARKET_OPEN_ET,
    REPLICATION_END,
    REPLICATION_START,
    UPDATE_END,
    UPDATE_START,
    WINSOR_LIMITS,
    config,
)

DATA_DIR = Path(config("DATA_DIR"))
OUTPUT_FILE = DATA_DIR / "clean_events.parquet"
FUNNEL_FILE = DATA_DIR / "clean_events_funnel.parquet"
SEASONS = {
    "2025Q4": (REPLICATION_START, REPLICATION_END),
    "2026Q3": (UPDATE_START, UPDATE_END),
}
EASTERN = "America/New_York"
MAX_CALL_DAY_GAP = (
    1  # the CIQ call date may differ from the I/B/E/S announce date by a day
)
N_REPORTING_WEEKS = 6  # the paper's Table 1 has six reporting weeks
MAX_PRICE_STALENESS_DAYS = (
    7  # a pre-announcement price older than this is treated as missing
)
WINSOR_COLS = ["price_pre", "surprise_pct", "coverage", "dispersion", "r_abn"]


def season_of(dates):
    """Label each date with its season ('2025Q4' or '2026Q3'), or NaN outside both windows."""
    season = pd.Series(np.nan, index=dates.index, dtype="object")
    for name, (start, end) in SEASONS.items():
        season[dates.between(start, end)] = name
    return season


def select_consensus(snapshots):
    """One row per firm-quarter: the announcement and the last consensus strictly before it."""
    keys = ["ticker", "fpedats"]
    snaps = snapshots[
        snapshots["curr_act"].isin(["USD"]) | snapshots["curr_act"].isna()
    ]
    snaps = snaps.sort_values("statpers")
    announced = (
        snaps.groupby(keys)
        .tail(1)[[*keys, "oftic", "anndats_act", "anntims_act", "actual"]]
        .rename(columns={"actual": "eps_actual"})
    )
    prior = snaps[snaps["statpers"] < snaps["anndats_act"]].groupby(keys).tail(1)
    prior = prior[[*keys, "meanest", "numest", "stdev"]].rename(
        columns={
            "meanest": "eps_consensus",
            "numest": "coverage",
            "stdev": "dispersion",
        }
    )
    return announced.merge(prior, on=keys, how="left")


def link_valid_on(left, right, on, date_col, start_col, end_col):
    """Left-join `right` onto `left`, keeping one link per left row that is valid on `date_col`.

    Links valid on the date win, and among them the lowest `_pref` column of `right` wins.
    Rows with no valid link keep NaN in the right-hand columns, so they stay countable.
    """
    right = right.copy()
    for col in (start_col, end_col):
        right[col] = pd.to_datetime(right[col], errors="coerce")
    right_cols = [c for c in right.columns if c not in on]
    merged = (
        left.reset_index(drop=True)
        .assign(_row=lambda d: np.arange(len(d)))
        .merge(right, on=on, how="left")
    )
    start, end, day = merged[start_col], merged[end_col], merged[date_col]
    active = (start.isna() | (start <= day)) & (end.isna() | (end >= day))
    merged["_inactive"] = ~active
    merged = merged.sort_values(["_row", "_inactive", "_pref"]).drop_duplicates("_row")
    merged[right_cols] = merged[right_cols].mask(merged["_inactive"])
    return merged.drop(columns=["_row", "_inactive", "_pref"]).reset_index(drop=True)


def add_permno_from_ibes(events, ibes_link):
    """Attach the CRSP permno for each I/B/E/S ticker, using the link valid at the announcement."""
    link = ibes_link.dropna(subset=["permno"]).assign(_pref=lambda d: d["score"])
    link["edate"] = pd.to_datetime(link["edate"])
    # Links still active when the table was built end on its refresh date (the most common
    # end date). Treat them as open-ended so they stay valid for later announcements.
    refresh_date = link["edate"].mode().iloc[0]
    link.loc[link["edate"] >= refresh_date, "edate"] = pd.NaT
    out = link_valid_on(
        events,
        link[["ticker", "permno", "sdate", "edate", "_pref"]],
        ["ticker"],
        "anndats_act",
        "sdate",
        "edate",
    )
    return out.drop(columns=["sdate", "edate"])


def add_eastern_call_time(calls):
    """Add the call time in New York and its calendar date (naive midnight)."""
    calls = calls.copy()
    calls["call_et"] = calls["call_utc"].dt.tz_convert(EASTERN)
    calls["call_date"] = calls["call_et"].dt.tz_localize(None).dt.normalize()
    return calls


def add_permno_from_ciq(calls, ciq_gvkey, ccm):
    """Attach gvkey (Capital IQ link) and CRSP permno (CRSP/Compustat link) to each call."""
    gv = ciq_gvkey.dropna(subset=["companyid", "gvkey"]).assign(
        companyid=lambda d: d["companyid"].astype("int64"), _pref=0
    )
    calls = link_valid_on(
        calls,
        gv[["companyid", "gvkey", "startdate", "enddate", "_pref"]],
        ["companyid"],
        "call_date",
        "startdate",
        "enddate",
    ).drop(columns=["startdate", "enddate"])
    links = ccm[ccm["linktype"].isin(["LC", "LU"]) & ccm["lpermno"].notna()].assign(
        permno=lambda d: d["lpermno"].astype("int64"),
        _pref=lambda d: d["linkprim"].map({"P": 0, "C": 1}).fillna(2),
    )
    calls = link_valid_on(
        calls,
        links[["gvkey", "permno", "linkdt", "linkenddt", "_pref"]],
        ["gvkey"],
        "call_date",
        "linkdt",
        "linkenddt",
    )
    return calls.drop(columns=["linkdt", "linkenddt"])


def match_calls(events, calls):
    """Attach to each event the CIQ call of the same firm within a day of its announcement.

    Events with no such call are dropped. If several calls qualify, the closest wins.
    """
    calls = calls.dropna(subset=["permno"]).assign(
        permno=lambda d: d["permno"].astype("int64")
    )
    call_cols = [
        "permno", "keydevid", "companyid", "gvkey", "call_utc", "call_et", "call_date",
        "transcript_available_utc",
    ]  # fmt: skip
    cand = (
        events.assign(permno=events["permno"].astype("int64"))
        .reset_index(names="event_row")
        .merge(calls[call_cols], on="permno", how="inner")
    )
    cand["gap_days"] = (cand["call_date"] - cand["anndats_act"]).abs().dt.days
    cand = cand[cand["gap_days"] <= MAX_CALL_DAY_GAP]
    cand = cand.sort_values(["event_row", "gap_days", "call_utc"])
    cand = cand.drop_duplicates("event_row")
    return cand.drop(columns=["event_row", "gap_days"]).reset_index(drop=True)


def trading_calendar(start, end):
    """NYSE trading days between `start` and `end` as naive midnight timestamps."""
    days = mcal.get_calendar("NYSE").valid_days(start_date=start, end_date=end)
    return pd.DatetimeIndex(days).tz_localize(None).normalize()


def add_event_date_and_session(events, trading_days):
    """Apply paper Eq. 5 and label the session of each call.

    A call at or before 16:00 ET on a trading day moves the stock that day; a later call,
    or a call on a non-trading day, moves it on the next trading day. Session is
    'pre_open' (before 9:30, or a non-trading day), 'post_close' (after 16:00) or 'intraday'.
    """
    close, opening = (
        time.fromisoformat(MARKET_CLOSE_ET),
        time.fromisoformat(MARKET_OPEN_ET),
    )
    events = events.copy()
    day = events["call_date"]
    call_time = events["call_et"].dt.time
    is_trading = day.isin(trading_days)
    after_close = call_time > close
    next_day = trading_days[trading_days.searchsorted(day.to_numpy(), side="right")]
    events["event_date"] = np.where(
        is_trading & ~after_close, day.to_numpy(), next_day.to_numpy()
    )
    events["session"] = np.select(
        [~is_trading | (call_time < opening), after_close],
        ["pre_open", "post_close"],
        default="intraday",
    )
    return events


def add_reporting_week(events):
    """Add the reporting week: 1 is the week starting on the season's anchor Monday.

    Weeks 0 and below fall before the first reporting week and are filtered out.
    """
    events = events.copy()
    monday = events["event_date"] - pd.to_timedelta(
        events["event_date"].dt.dayofweek, unit="D"
    )
    anchor = events["season"].map(FIRST_REPORTING_MONDAY)
    events["week"] = (monday - anchor).dt.days // 7 + 1
    return events


def add_half(events):
    """Label events on or before their season's median event date as 'early', else 'late'."""
    median_date = events.groupby("season")["event_date"].transform("median")
    return events.assign(
        half=np.where(events["event_date"] <= median_date, "early", "late")
    )


def add_next_open_and_readiness(events, trading_days):
    """Add when a trader could next act on a call and whether its transcript was ready by then.

    `next_open_et` is the 9:30 ET open of the event date for pre-open and post-close calls (a
    post-close call's event date is already the next trading day) and of the following trading
    day for intraday calls, whose same-day open has passed. `transcript_ready_before_open` is
    True when the first transcript version existed by that open.
    """
    opening = time.fromisoformat(MARKET_OPEN_ET)
    events = events.copy()
    day = events["event_date"]
    following = trading_days[trading_days.searchsorted(day.to_numpy(), side="right")]
    open_day = np.where(
        events["session"] == "intraday", following.to_numpy(), day.to_numpy()
    )
    open_offset = pd.Timedelta(hours=opening.hour, minutes=opening.minute)
    events["next_open_et"] = (
        pd.Series(open_day, index=events.index) + open_offset
    ).dt.tz_localize(EASTERN)
    available = events["transcript_available_at_utc"]
    events["transcript_lag_hours"] = (
        available - events["call_utc"]
    ).dt.total_seconds() / 3600
    events["transcript_ready_before_open"] = available <= events["next_open_et"]
    return events


def add_price_pre(events, prices):
    """Attach `price_pre`: the last CRSP close strictly before the event date.

    `prices` needs `permno`, `date` and `prc` (CRSP stores bid/ask midpoints as negative
    prices, so the absolute value is used). A price older than MAX_PRICE_STALENESS_DAYS is
    treated as missing.
    """
    prices = prices.assign(
        price_pre=prices["prc"].abs(), permno=prices["permno"].astype("int64")
    )
    prices = prices[["permno", "date", "price_pre"]].sort_values("date")
    left = events.assign(permno=events["permno"].astype("int64")).sort_values(
        "event_date"
    )
    merged = pd.merge_asof(
        left,
        prices,
        left_on="event_date",
        right_on="date",
        by="permno",
        direction="backward",
        allow_exact_matches=False,
        tolerance=pd.Timedelta(days=MAX_PRICE_STALENESS_DAYS),
    )
    return merged.drop(columns="date").reset_index(drop=True)


def add_surprise_pct(events):
    """Add the earnings surprise in percent of the pre-announcement price (paper Eq. 7)."""
    surprise = events["eps_actual"].astype(float) - events["eps_consensus"].astype(
        float
    )
    return events.assign(surprise_pct=100 * surprise / events["price_pre"])


def winsorize_by_season(events, cols, limits=WINSOR_LIMITS):
    """Clip each column in `cols` at its season's lower and upper quantile (Table 1 caption)."""
    events = events.copy()
    for col in [c for c in cols if c in events.columns]:
        values = events[col].astype("float64")
        low = values.groupby(events["season"]).transform(
            lambda s: s.quantile(limits[0])
        )
        high = values.groupby(events["season"]).transform(
            lambda s: s.quantile(limits[1])
        )
        events[col] = values.clip(lower=low, upper=high)
    return events


def build_events(prices=None, sic=None):
    """Run the cleaning pipeline; return the event table and the filter-by-filter funnel.

    `prices` (permno, date, prc) adds `price_pre`, `surprise_pct` and winsorizing, and drops
    events with no recent price. `sic` (gvkey, ff12) adds the Fama-French industry.
    """
    funnel = []

    def log(step, df):
        """Record how many events each season and week has after a cleaning step."""
        week_of = df["anndats_act"] - pd.to_timedelta(
            df["anndats_act"].dt.dayofweek, unit="D"
        )
        counts = df.groupby(["season", week_of.rename("week_of")]).size()
        for (season, week), n in counts.items():
            funnel.append(
                {"step": step, "season": season, "week_of": week, "n": int(n)}
            )

    events = select_consensus(load_ibes_quarterly())
    events["season"] = season_of(events["anndats_act"])
    events = events[events["season"].notna()]
    log("I/B/E/S announcements in a season window", events)
    events = events[events["eps_actual"].notna()]
    log("with actual EPS", events)
    events = events[events["eps_consensus"].notna()]
    log("with a consensus before the announcement", events)

    ibes_link = load_link_table("ibes_crsp_link")
    events = add_permno_from_ibes(events, ibes_link)
    events = events[events["permno"].notna()]
    log("linked to a CRSP permno", events)

    calls = add_eastern_call_time(load_transcript_events())
    calls = add_permno_from_ciq(
        calls, load_link_table("ciq_gvkey"), load_link_table("ccm_link")
    )
    events = match_calls(events, calls)
    log("matched to a Capital IQ earnings call", events)

    days = trading_calendar("2025-01-01", "2027-03-31")
    events = add_event_date_and_session(events, days)
    events["season"] = season_of(events["event_date"])
    events = events[events["season"].notna()]
    log("event date inside the season window", events)

    events = events.sort_values("call_et").drop_duplicates(["permno", "season"])
    log("one event per firm and season", events)

    events = add_reporting_week(events)
    events = events[events["week"].between(1, N_REPORTING_WEEKS)]
    log("within the paper's six reporting weeks", events)

    if prices is not None:
        events = add_price_pre(events, prices)
        events = events[events["price_pre"].notna()]
        log("with a pre-announcement price", events)
        events = add_surprise_pct(events)
    events = add_half(events)

    events = events.rename(
        columns={
            "ticker": "ibes_ticker",
            "oftic": "ticker",
            "call_et": "call_time_et",
            "transcript_available_utc": "transcript_available_at_utc",
        }
    )
    events["event_id"] = (
        events["permno"].astype(str) + "_" + events["fpedats"].dt.strftime("%Y%m%d")
    )
    events = add_next_open_and_readiness(events, days)
    if sic is not None:
        events = events.merge(sic[["gvkey", "ff12"]], on="gvkey", how="left")
    events = winsorize_by_season(events, WINSOR_COLS)
    keep = [
        "event_id", "permno", "gvkey", "ticker", "ibes_ticker", "keydevid", "companyid",
        "call_time_et", "call_utc", "transcript_available_at_utc", "event_date", "session",
        "next_open_et", "transcript_lag_hours", "transcript_ready_before_open",
        "season", "week", "half", "fpedats", "anndats_act", "eps_actual", "eps_consensus",
        "coverage", "dispersion",
    ]  # fmt: skip
    keep += [c for c in ["price_pre", "surprise_pct", "ff12"] if c in events.columns]
    return events[keep].reset_index(drop=True), pd.DataFrame(funnel)


if __name__ == "__main__":
    from event_returns import add_event_returns
    from pull_compustat_sic import load_ff12
    from pull_crsp_daily import load_crsp_daily, load_market_daily

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    prices = load_crsp_daily()
    clean, funnel_table = build_events(prices=prices, sic=load_ff12())
    # Returns are attached after winsorizing, so r_abn and its legs stay raw for the
    # rank regressions (review of #4); Table 1 must clip r_abn itself if it should.
    clean = add_event_returns(clean, prices, load_market_daily())
    clean.to_parquet(OUTPUT_FILE)
    funnel_table.to_parquet(FUNNEL_FILE)
    steps = funnel_table["step"].unique()
    counts = funnel_table.groupby(["step", "season"])["n"].sum().unstack("season")
    print(counts.reindex(steps).to_string())
    print(clean.groupby(["season", "week"]).size().unstack(0).to_string())
