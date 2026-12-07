"""A small synthetic events table shaped like clean_events.parquet, for tests that run in CI.

Not real data: every value is random (seeded from settings.RANDOM_SEED). Built through the
real cleaning functions so the fixture stays consistent with the pipeline.
"""

import numpy as np
import pandas as pd

from clean_events import (
    add_eastern_call_time,
    add_event_date_and_session,
    add_half,
    add_next_open_and_readiness,
    add_reporting_week,
    add_surprise_pct,
    winsorize_by_season,
)
from paper_values import FF12_INDUSTRIES
from settings import FIRST_REPORTING_MONDAY, RANDOM_SEED

TRADING_DAYS = pd.bdate_range(
    "2025-09-01", "2026-01-31"
)  # no holidays: enough for a fixture


def make_synthetic_events(n=400, seed=RANDOM_SEED):
    """Return `n` fake 2025Q4 announcements with every column of clean_events plus price,
    surprise, abnormal return and industry."""
    rng = np.random.default_rng(seed)
    start = FIRST_REPORTING_MONDAY["2025Q4"]
    # Stop before the last Friday: a post-close call that day would roll into week 7.
    last_day = start + pd.Timedelta(days=5 * 7 + 4)
    days = rng.choice(
        TRADING_DAYS[(TRADING_DAYS >= start) & (TRADING_DAYS < last_day)], n
    )
    minutes = rng.integers(6 * 60, 20 * 60, n)
    call_et = pd.to_datetime(days) + pd.to_timedelta(minutes, unit="m")
    calls = pd.DataFrame(
        {
            "call_utc": pd.DatetimeIndex(call_et)
            .tz_localize("America/New_York")
            .tz_convert("UTC")
        }
    )
    events = add_event_date_and_session(add_eastern_call_time(calls), TRADING_DAYS)
    events["transcript_available_at_utc"] = events["call_utc"] + pd.to_timedelta(
        rng.lognormal(1.0, 0.8, n), unit="h"
    )
    events["season"] = "2025Q4"
    events = add_half(add_reporting_week(events))
    events["permno"] = np.arange(10000, 10000 + n)
    events["event_id"] = events["permno"].astype(str) + "_20250930"
    events["gvkey"] = [f"{i:06d}" for i in range(n)]
    consensus = rng.normal(0.5, 1.0, n)
    events["eps_consensus"] = consensus
    events["eps_actual"] = consensus + rng.normal(0, 0.2, n)
    events["price_pre"] = rng.lognormal(3.4, 1.0, n)
    events["coverage"] = rng.integers(1, 20, n).astype(float)
    events["dispersion"] = rng.gamma(2.0, 0.05, n)
    events["r_abn"] = rng.normal(0, 0.1, n)
    events["ff12"] = rng.choice(FF12_INDUSTRIES, n)
    events["fpedats"] = pd.Timestamp("2025-09-30")
    events["anndats_act"] = events["call_date"]
    events = add_surprise_pct(events)
    events = add_next_open_and_readiness(events, TRADING_DAYS)
    events = winsorize_by_season(
        events, ["price_pre", "surprise_pct", "coverage", "dispersion", "r_abn"]
    )
    events = events.rename(columns={"call_et": "call_time_et"}).drop(
        columns="call_date"
    )
    return events.reset_index(drop=True)
