"""Unit tests for the cleaning logic in clean_events.py, on hand-built inputs."""

import numpy as np
import pandas as pd
import pytest

from clean_events import (
    add_eastern_call_time,
    add_event_date_and_session,
    add_next_open_and_readiness,
    add_permno_from_ibes,
    add_price_pre,
    add_reporting_week,
    add_surprise_pct,
    link_valid_on,
    winsorize_by_season,
)

TRADING_DAYS = pd.DatetimeIndex(
    ["2025-10-30", "2025-10-31", "2025-11-03", "2025-11-04"]
)


@pytest.mark.parametrize(
    ("utc_time", "event_date", "session"),
    [
        ("2025-10-31 12:00", "2025-10-31", "pre_open"),  # 08:00 EDT, before the open
        ("2025-10-31 17:00", "2025-10-31", "intraday"),  # 13:00 EDT
        ("2025-10-31 21:00", "2025-11-03", "post_close"),  # 17:00 EDT, Friday -> Monday
        (
            "2025-11-01 15:00",
            "2025-11-03",
            "pre_open",
        ),  # Saturday -> Monday, before its open
        (
            "2025-11-03 21:00",
            "2025-11-03",
            "intraday",
        ),  # 16:00 EST: exactly at the close counts
        ("2025-11-03 21:01", "2025-11-04", "post_close"),  # 16:01 EST: after the close
    ],
)
def test_event_date_rule(utc_time, event_date, session):
    """Eq. 5, including the 16:00 boundary, weekends and the November DST change."""
    calls = pd.DataFrame({"call_utc": pd.to_datetime([utc_time]).tz_localize("UTC")})
    out = add_event_date_and_session(add_eastern_call_time(calls), TRADING_DAYS)
    assert out["event_date"].iloc[0] == pd.Timestamp(event_date)
    assert out["session"].iloc[0] == session


def test_link_uses_only_the_link_valid_on_the_date():
    """An expired link must not be used; a firm with only expired or no links stays unlinked."""
    left = pd.DataFrame(
        {
            "ticker": ["A", "B", "C"],
            "day": pd.to_datetime(["2025-10-15"] * 3),
        }
    )
    right = pd.DataFrame(
        {
            "ticker": ["A", "A", "B"],
            "permno": [1, 2, 3],
            "sdate": pd.to_datetime(["2020-01-01", "2025-01-02", "2020-01-01"]),
            "edate": pd.to_datetime(["2025-01-01", None, "2025-01-01"]),
            "_pref": [0, 0, 0],
        }
    )
    out = link_valid_on(left, right, ["ticker"], "day", "sdate", "edate")
    assert out["permno"].iloc[0] == 2
    assert np.isnan(out["permno"].iloc[1]) and np.isnan(out["permno"].iloc[2])


def test_ibes_links_active_at_refresh_stay_valid_for_later_events():
    """A link ending on the table's refresh date is current, so 2026 events keep it.

    ibcrsphist marks active links as ending on its refresh date (2025-12-31); without this
    rule every 2026 announcement would lose its permno. A link that really expired stays expired.
    """
    refresh = "2025-12-31"
    link = pd.DataFrame(
        {
            "ticker": ["A", "B", "F1", "F2"],
            "permno": [1, 2, 3, 4],
            "sdate": pd.to_datetime(["2000-01-01"] * 4),
            "edate": pd.to_datetime([refresh, "2004-05-15", refresh, refresh]),
            "score": [1.0] * 4,
        }
    )
    events = pd.DataFrame(
        {"ticker": ["A", "B"], "anndats_act": pd.to_datetime(["2026-07-15"] * 2)}
    )
    out = add_permno_from_ibes(events, link)
    assert out["permno"].iloc[0] == 1
    assert np.isnan(out["permno"].iloc[1])


def test_reporting_week_counts_from_the_anchor_monday():
    """Week 1 starts on the 2025Q4 anchor (Oct 6); earlier events get week 0 and are dropped."""
    events = pd.DataFrame(
        {
            "season": ["2025Q4"] * 4,
            "event_date": pd.to_datetime(
                ["2025-10-03", "2025-10-06", "2025-10-17", "2025-11-14"]
            ),
        }
    )
    assert add_reporting_week(events)["week"].tolist() == [0, 1, 2, 6]


def _events_with_transcripts(session, call_utc, event_date, available_utc):
    """One-row events table for the next-open readiness tests."""
    return pd.DataFrame(
        {
            "session": [session],
            "call_utc": pd.to_datetime([call_utc]).tz_localize("UTC"),
            "event_date": pd.to_datetime([event_date]),
            "transcript_available_at_utc": pd.to_datetime([available_utc]).tz_localize(
                "UTC"
            ),
        }
    )


@pytest.mark.parametrize(
    ("session", "call_utc", "event_date", "available_utc", "ready"),
    [
        # pre-open call 08:00 EDT: transcript at 09:00 EDT is before the 09:30 open, 10:00 is not
        ("pre_open", "2025-10-31 12:00", "2025-10-31", "2025-10-31 13:00", True),
        ("pre_open", "2025-10-31 12:00", "2025-10-31", "2025-10-31 14:00", False),
        # intraday call: the same-day open has passed, so the next open (Mon 09:30 EST) counts
        ("intraday", "2025-10-31 17:00", "2025-10-31", "2025-11-01 12:00", True),
        # post-close call: event date is already Monday, whose open is the deadline
        ("post_close", "2025-10-31 21:00", "2025-11-03", "2025-10-31 22:00", True),
    ],
)
def test_transcript_readiness_before_next_open(
    session, call_utc, event_date, available_utc, ready
):
    """The deadline is the next open a trader could use, which depends on the call's session."""
    events = _events_with_transcripts(session, call_utc, event_date, available_utc)
    out = add_next_open_and_readiness(events, TRADING_DAYS)
    assert bool(out["transcript_ready_before_open"].iloc[0]) is ready


def test_price_pre_is_the_last_close_strictly_before_the_event():
    """The event-day close must not leak in; negative CRSP prices are midpoints; stale prices drop."""
    prices = pd.DataFrame(
        {
            "permno": [1, 1],
            "date": pd.to_datetime(["2025-10-30", "2025-10-31"]),
            "prc": [-10.0, 12.0],
        }
    )
    events = pd.DataFrame(
        {
            "permno": [1, 1, 1],
            "event_date": pd.to_datetime(["2025-10-31", "2025-11-03", "2025-11-20"]),
        }
    )
    out = add_price_pre(events, prices).sort_values("event_date")
    assert (
        out["price_pre"].iloc[0] == 10.0
    )  # last close strictly before Oct 31 is Oct 30
    assert out["price_pre"].iloc[1] == 12.0
    assert np.isnan(out["price_pre"].iloc[2])  # last price is 20 days old


def test_surprise_pct_is_percent_of_price():
    """A $0.10 beat on a $50 stock is a 0.2 percent surprise."""
    events = pd.DataFrame(
        {"eps_actual": [1.1], "eps_consensus": [1.0], "price_pre": [50.0]}
    )
    assert add_surprise_pct(events)["surprise_pct"].iloc[0] == pytest.approx(0.2)


def test_winsorize_clips_each_season_at_its_own_quantiles():
    """Extreme values are clipped to the 1st/99th percentiles of their own season only."""
    values = list(range(1, 101))
    events = pd.DataFrame(
        {"season": ["A"] * 100 + ["B"] * 100, "x": values + [v * 10 for v in values]}
    )
    out = winsorize_by_season(events, ["x"], limits=(0.01, 0.99))
    assert out.loc[events["season"] == "A", "x"].max() == pytest.approx(99.01)
    assert out.loc[events["season"] == "B", "x"].max() == pytest.approx(990.1)
