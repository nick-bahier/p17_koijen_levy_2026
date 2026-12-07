"""Split each event-day return into its overnight and intraday legs and adjust for the market.

For security i on trading day t, with open O_t, close C_t and CRSP total return R_t,

    r_cc = R_t                        close to close, splits and distributions included
    r_id = C_t / O_t - 1              open to close, never crosses an ex-date
    r_on = (1 + R_t) / (1 + r_id) - 1 previous close to open

so (1 + r_on)(1 + r_id) = 1 + r_cc holds exactly. Splits and distributions take effect
at the open, so they belong to the overnight leg; on a day without them r_on equals
O_t / C_{t-1} - 1, which the `wrds` tests check on the real data. A missing open, or a
close that is a bid/ask midpoint (negative CRSP price), leaves both legs missing.

Market-adjusted returns subtract the same leg of the market proxy (VTI, paper Section 2.3):
r_abn = r_cc - r_m, r_abn_on = r_on - r_m_on, r_abn_id = r_id - r_m_id. The drift is the
compounded stock return over the DRIFT_DAYS trading days after the event day minus the
compounded market return over the same days, and is missing unless every day is there.
"""

import numpy as np
import pandas as pd

from settings import DRIFT_DAYS

LEGS = ["r_cc", "r_on", "r_id"]
MARKET_LEGS = ["r_m", "r_m_on", "r_m_id"]
ABNORMAL = ["r_abn", "r_abn_on", "r_abn_id"]


def daily_legs(prices):
    """Add r_cc, r_on and r_id to daily rows with openprc, prc and ret."""
    out = prices.copy()
    close = out["prc"].where(out["prc"] > 0)
    opening = out["openprc"].where(out["openprc"] > 0)
    out["r_cc"] = out["ret"]
    out["r_id"] = close / opening - 1
    out["r_on"] = (1 + out["ret"]) / (1 + out["r_id"]) - 1
    return out


def forward_return(prices, calendar, days=DRIFT_DAYS):
    """Compounded return over the `days` trading days after each date, one column per permno.

    Returns are laid on the trading calendar first, so a day a security did not trade is a
    gap, and any window containing a gap, or running past the calendar's end, is missing.
    """
    calendar = pd.DatetimeIndex(sorted(pd.unique(calendar)))
    wide = prices.pivot(index="date", columns="permno", values="ret")
    gross = 1 + wide.reindex(calendar).astype(float)
    growth = 1
    for k in range(1, days + 1):
        growth = growth * gross.shift(-k)
    return growth - 1


def add_event_returns(events, prices, market, days=DRIFT_DAYS):
    """Attach the return legs, the market legs, the abnormal legs and the drift to each event.

    `events` needs permno and event_date. `prices` and `market` are daily rows with permno,
    date, openprc, prc and ret (pull_crsp_daily.load_crsp_daily / load_market_daily).
    """
    events = events.reset_index(drop=True)
    events = events.assign(permno=events["permno"].astype("int64"))
    stock = daily_legs(prices)[["permno", "date", *LEGS]]
    out = events.merge(
        stock.rename(columns={"date": "event_date"}),
        on=["permno", "event_date"],
        how="left",
    )
    mkt = daily_legs(market)[["date", *LEGS]]
    mkt = mkt.rename(columns=dict(zip(["date", *LEGS], ["event_date", *MARKET_LEGS])))
    out = out.merge(mkt, on="event_date", how="left")
    for abn, leg, m in zip(ABNORMAL, LEGS, MARKET_LEGS):
        out[abn] = out[leg] - out[m]

    calendar = market["date"]
    ahead = forward_return(prices[prices["permno"].isin(out["permno"])], calendar, days)
    ahead = ahead.rename_axis(index="event_date", columns="permno").reset_index()
    ahead = ahead.melt(id_vars="event_date", value_name="stock_ahead")
    out = out.merge(ahead, on=["event_date", "permno"], how="left")
    market_ahead = forward_return(market, calendar, days).iloc[:, 0]
    out["drift_5d"] = out["stock_ahead"] - out["event_date"].map(market_ahead)
    return out.drop(columns="stock_ahead")


def compounding_gap(df):
    """Largest |(1 + r_on)(1 + r_id) - (1 + r_cc)| over rows where all three legs exist."""
    gap = (1 + df["r_on"]) * (1 + df["r_id"]) - (1 + df["r_cc"])
    return float(gap.abs().max())


def overnight_vs_raw(prices):
    """Overnight leg against O_t / C_{t-1} - 1 on days with no distribution or split.

    Returns the absolute differences. A day qualifies when ret equals retx and the CRSP
    adjustment factor did not change, so the raw prices are directly comparable.
    """
    legs = daily_legs(prices.sort_values(["permno", "date"]))
    prev_close = legs.groupby("permno")["prc"].shift().where(lambda p: p > 0)
    clean = pd.Series(
        np.isclose(legs["ret"], legs["retx"], atol=1e-10), index=legs.index
    )
    if "cfacpr" in legs:
        clean &= legs["cfacpr"].eq(legs.groupby("permno")["cfacpr"].shift())
    raw = legs["openprc"].where(legs["openprc"] > 0) / prev_close - 1
    return (legs["r_on"] - raw)[clean].dropna().abs()


def source_agreement(crsp, live):
    """Absolute difference in daily return where CRSP and the live source cover the same day."""
    both = crsp[["permno", "date", "ret"]].merge(
        live[["permno", "date", "ret"]],
        on=["permno", "date"],
        suffixes=("_crsp", "_live"),
    )
    return (both["ret_crsp"] - both["ret_live"]).abs().dropna()
