"""Tests of the validation helpers and, with the WRDS pulls, of the data itself."""

import pandas as pd
import pytest

from clean_events import FUNNEL_FILE, SEASONS, trading_calendar
from clean_events import OUTPUT_FILE as EVENTS_FILE
from pull_compustat_eps import OUTPUT_FILE as COMPUSTAT_FILE
from tolerances import (
    EPS_MATCH_MIN_SHARE,
    MAX_SHARE_REMOVED,
    MAX_TRADING_DAYS_WITHOUT_EVENTS,
)
from validation import (
    FILTER_LIMIT_KEYS,
    eps_match_share,
    events_with_later_split,
    filter_removal_shares,
    longest_gap_in_trading_days,
    reconcile_eps,
)

wrds = pytest.mark.wrds


def test_longest_gap_counts_empty_trading_days_inside_the_body_of_the_season():
    """A three-day hole in the middle is found; thin edges outside the quantiles are ignored."""
    days = pd.bdate_range("2025-10-06", "2025-10-31")
    dates = [d for d in days if d not in pd.bdate_range("2025-10-15", "2025-10-17")]
    assert longest_gap_in_trading_days(dates, days, lower=0.0, upper=1.0) == 3


def test_reconcile_eps_matches_either_compustat_definition():
    """An event matches if basic or diluted Compustat EPS is within tolerance of I/B/E/S."""
    events = pd.DataFrame(
        {
            "gvkey": ["1", "2", "3"],
            "fpedats": pd.to_datetime(["2025-09-30"] * 3),
            "eps_actual": [1.00, 1.00, 1.00],
        }
    )
    compustat = pd.DataFrame(
        {
            "gvkey": ["1", "2", "3"],
            "datadate": pd.to_datetime(["2025-09-30"] * 3),
            "epspxq": [1.02, 2.00, 5.0],
            "epsfxq": [0.5, 1.01, None],
        }
    )
    rec = reconcile_eps(events, compustat, tol=0.05)
    assert rec["matched"].tolist() == [True, True, False]
    assert eps_match_share(rec) == pytest.approx(2 / 3)


@pytest.fixture(scope="module")
def funnel():
    """The cleaning funnel; skips until clean_events has run."""
    if not FUNNEL_FILE.exists():
        pytest.skip("clean_events_funnel.parquet not built yet")
    return pd.read_parquet(FUNNEL_FILE)


@pytest.fixture(scope="module")
def events():
    """The clean events; skips until clean_events has run."""
    if not EVENTS_FILE.exists():
        pytest.skip("clean_events.parquet not built yet")
    return pd.read_parquet(EVENTS_FILE)


@wrds
@pytest.mark.parametrize("season", list(SEASONS))
def test_events_have_no_long_coverage_gap(events, season):
    """Coverage through time has no unexplained break: no long run of empty trading days."""
    dates = events.loc[events["season"] == season, "event_date"]
    days = trading_calendar("2025-01-01", "2027-03-31")
    assert longest_gap_in_trading_days(dates, days) <= MAX_TRADING_DAYS_WITHOUT_EVENTS


NO_TRANSCRIPT_FINDING = (
    "Finding: about 20 percent of permno-linked announcements have no Capital IQ earnings call "
    "(mostly small firms), twice the 10 percent expected when the threshold was fixed. The "
    "threshold stays as committed; the funnel table reports the real number."
)


@wrds
@pytest.mark.parametrize("season", list(SEASONS))
@pytest.mark.parametrize(
    "step",
    [
        "with a consensus before the announcement",
        pytest.param(
            "matched to a Capital IQ earnings call",
            marks=pytest.mark.xfail(reason=NO_TRANSCRIPT_FINDING, strict=False),
        ),
        "one event per firm and season",
    ],
)
def test_each_filter_removes_about_as_many_events_as_expected(funnel, season, step):
    """Every filter stays within the share of events we said in advance it would remove."""
    removed = filter_removal_shares(funnel, season).loc[step, "share_removed"]
    assert removed <= MAX_SHARE_REMOVED[FILTER_LIMIT_KEYS[step]]


EPS_FINDING = (
    "Finding: only about 51 percent (2025Q4) and 52 percent (2026Q3) of events match within "
    "$0.05, against the 75 percent expected when the threshold was fixed. I/B/E/S actuals are "
    "'street' (adjusted) EPS while Compustat is GAAP, so they differ for about half of firms "
    "(for example PEP 2.29 vs 1.90, STZ 3.63 vs 2.65). The threshold stays as committed; the "
    "reconciliation table reports the real number."
)


@wrds
@pytest.mark.xfail(reason=EPS_FINDING, strict=False)
@pytest.mark.parametrize("season", list(SEASONS))
def test_ibes_actual_eps_reconciles_with_compustat(events, season):
    """I/B/E/S actual EPS agrees with Compustat for most events, so surprises are not unit errors."""
    if not COMPUSTAT_FILE.exists():
        pytest.skip("compustat_eps.parquet not pulled yet")
    compustat = pd.read_parquet(COMPUSTAT_FILE)
    rec = reconcile_eps(events[events["season"] == season], compustat)
    assert len(rec) > 0
    assert eps_match_share(rec) >= EPS_MATCH_MIN_SHARE


def test_later_split_flags_events_before_a_factor_change():
    """The factor comes from the last close before the event, the row price_pre uses.

    Event a is a day before the factor change and event b is ON the change day (a 2-for-1
    split that takes effect on the event date): both have an unadjusted price_pre, so both
    are flagged. Event c, after the change, and firm 2, without any, are not.
    """
    days = pd.bdate_range("2025-10-27", periods=4)
    crsp = pd.DataFrame(
        {
            "permno": [1] * 4 + [2] * 4,
            "date": list(days) * 2,
            "cfacpr": [1.0, 1.0, 2.0, 2.0, 1.0, 1.0, 1.0, 1.0],
        }
    )
    events = pd.DataFrame(
        {
            "event_id": ["a", "b", "c", "d"],
            "permno": [1, 1, 1, 2],
            "event_date": [days[1], days[2], days[3], days[2]],
        }
    )
    assert events_with_later_split(events, crsp).tolist() == [True, True, False, False]
