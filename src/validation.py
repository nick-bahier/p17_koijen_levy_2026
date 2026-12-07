"""Data-validation helpers: checks of our data against independent sources and identities.

Pure functions, used by the tests (test_validation.py) and by the validation tables and
figures (create_tables.py, create_figures.py). Tolerances live in tolerances.py.
"""

import pandas as pd

from tolerances import EPS_MATCH_ABS_USD

# Funnel step -> key of tolerances.MAX_SHARE_REMOVED that bounds how much it may remove.
FILTER_LIMIT_KEYS = {
    "with a consensus before the announcement": "no_consensus",
    "matched to a Capital IQ earnings call": "no_transcript",
    "with a pre-announcement price": "no_price",
    "one event per firm and season": "duplicate",
}


def longest_gap_in_trading_days(event_dates, trading_days, lower=0.05, upper=0.95):
    """Longest run of consecutive trading days without any event, between two date quantiles.

    The edges of an earnings season are naturally sparse, so only the stretch between the
    `lower` and `upper` quantiles of the event dates is checked.
    """
    dates = pd.to_datetime(pd.Series(event_dates)).dt.normalize()
    first, last = dates.quantile(lower), dates.quantile(upper)
    days = trading_days[(trading_days >= first) & (trading_days <= last)]
    longest = run = 0
    for has_event in days.isin(dates):
        run = 0 if has_event else run + 1
        longest = max(longest, run)
    return longest


def filter_removal_shares(funnel, season):
    """Share of events each funnel step removed relative to the step before it, for one season."""
    counts = funnel[funnel["season"] == season].groupby("step", sort=False)["n"].sum()
    removed = 1 - counts / counts.shift(1)
    return pd.DataFrame({"n": counts, "share_removed": removed})


def reconcile_eps(events, compustat, tol=EPS_MATCH_ABS_USD):
    """Compare I/B/E/S actual EPS with Compustat's basic and diluted quarterly EPS.

    An event matches if either Compustat EPS is within `tol` dollars of the I/B/E/S actual.
    Events with no Compustat row for their fiscal quarter end are not compared.
    """
    merged = events.merge(
        compustat,
        left_on=["gvkey", "fpedats"],
        right_on=["gvkey", "datadate"],
        how="inner",
    )
    actual = merged["eps_actual"].astype(float)
    gaps = pd.concat(
        [(merged["epspxq"] - actual).abs(), (merged["epsfxq"] - actual).abs()], axis=1
    )
    merged["abs_diff"] = gaps.min(axis=1)
    merged["matched"] = merged["abs_diff"] <= tol
    return merged


def eps_match_share(reconciled):
    """Share of compared events whose I/B/E/S and Compustat EPS agree within tolerance."""
    return float(reconciled["matched"].mean())


def events_with_later_split(events, crsp):
    """Flag events whose price_pre is on a different split basis than today's I/B/E/S EPS.

    `crsp` needs permno, date and cfacpr (the cumulative factor to adjust prices). The factor
    is read from the same CRSP row as `price_pre` (the last close strictly before the event
    date), so a split taking effect on the event date itself is flagged: the pre-split close
    is unadjusted while I/B/E/S EPS is adjusted today, and the surprise as a percent of price
    is off. Only changes up to the end of the CRSP data are seen, so the flag is a lower bound.
    """
    crsp = crsp.dropna(subset=["cfacpr"])
    last = crsp.sort_values(["permno", "date"]).groupby("permno")["cfacpr"].last()
    left = (
        events[["event_id", "permno", "event_date"]]
        .assign(permno=lambda d: d["permno"].astype("int64"))
        .sort_values("event_date")
    )
    at_event = pd.merge_asof(
        left,
        crsp.sort_values("date")[["permno", "date", "cfacpr"]],
        left_on="event_date",
        right_on="date",
        by="permno",
        direction="backward",
        allow_exact_matches=False,
    )
    changed = (at_event["cfacpr"] - at_event["permno"].map(last)).abs() > 1e-9
    flags = pd.Series(changed.to_numpy(), index=at_event["event_id"].to_numpy())
    return events["event_id"].map(flags).fillna(False).astype(bool)
