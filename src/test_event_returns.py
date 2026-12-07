"""Tests for the market data and return legs (Part 1).

The first group runs everywhere on hand-built prices. The `wrds` group checks the real
pulls and is skipped when WRDS_USERNAME is not set (GitHub Actions). Its tolerances are
fixed here before any of our numbers exist.
"""

import numpy as np
import pandas as pd
import pytest

from event_returns import (
    add_event_returns,
    compounding_gap,
    daily_legs,
    overnight_vs_raw,
    source_agreement,
)
from paper_values import FF12_INDUSTRIES
from pull_compustat_sic import FF12_RANGES, sic_to_ff12
from pull_crsp_daily import fill_with_live
from pull_live_prices import to_crsp_shape, yahoo_symbol

# Tolerances for the real data, committed before the first pull.
MIN_OPEN_SHARE = 0.98  # share of events whose event day has a CRSP open price
MIN_CLOSE_SHARE = 0.99  # share of events with a close-to-close return
MAX_COMPOUND_GAP = 1e-10  # legs compound to close-to-close (exact by construction)
RAW_OVERNIGHT_TOL = 1e-4  # 1 bp: r_on against O_t / C_{t-1} - 1 on plain days
RAW_OVERNIGHT_SHARE = 0.99  # share of plain days within RAW_OVERNIGHT_TOL
LIVE_MEDIAN_TOL = 1e-4  # 1 bp: median |CRSP ret - live ret| on shared days
LIVE_TOL, LIVE_SHARE = 1e-3, 0.95  # 95% of shared days within 10 bp

DAYS = pd.to_datetime(
    ["2025-10-27", "2025-10-28", "2025-10-29", "2025-10-30", "2025-10-31",
     "2025-11-03", "2025-11-04", "2025-11-05"]
)  # fmt: skip


def prices_one(rows):
    """Daily rows for one security from (date, open, close, ret, retx) tuples."""
    df = pd.DataFrame(rows, columns=["date", "openprc", "prc", "ret", "retx"])
    return df.assign(permno=1, date=pd.to_datetime(df["date"]))


def test_legs_on_a_plain_day():
    """Close 100, open 102, close 103.02: overnight 2%, intraday 1%, together 3.02%."""
    legs = daily_legs(prices_one([("2025-10-28", 102.0, 103.02, 0.0302, 0.0302)]))
    assert legs["r_on"].iloc[0] == pytest.approx(0.02)
    assert legs["r_id"].iloc[0] == pytest.approx(0.01)


def test_split_goes_to_the_overnight_leg():
    """A 2-for-1 split at the open: raw prices halve, but the overnight leg is the true 2%."""
    legs = daily_legs(prices_one([("2025-10-28", 51.0, 50.5, 0.01, 0.01)]))
    assert legs["r_on"].iloc[0] == pytest.approx(51.0 * 2 / 100 - 1)
    assert legs["r_id"].iloc[0] == pytest.approx(50.5 / 51.0 - 1)


def test_dividend_day_compounds_exactly():
    """A $1 dividend going ex: the legs still compound to CRSP's total return."""
    legs = daily_legs(prices_one([("2025-10-28", 99.5, 100.0, 0.01, 0.0)]))
    assert compounding_gap(legs) < 1e-12
    assert legs["r_id"].iloc[0] == pytest.approx(100 / 99.5 - 1)


def test_unusable_prices_leave_the_legs_missing():
    """No open, a zero open, or a bid/ask midpoint close: legs missing, r_cc kept."""
    legs = daily_legs(
        prices_one(
            [
                ("2025-10-28", np.nan, 10.0, 0.01, 0.01),
                ("2025-10-29", 0.0, 10.0, 0.01, 0.01),
                ("2025-10-30", 9.9, -10.0, 0.01, 0.01),
            ]
        )  # fmt: skip
    )
    assert legs[["r_on", "r_id"]].isna().all(axis=None)
    assert legs["r_cc"].eq(0.01).all()


def flat_market(ret=0.001):
    """A market proxy that opens and closes on every day of DAYS with a fixed split."""
    return pd.DataFrame(
        {"permno": 99, "date": DAYS, "openprc": 100.0, "prc": 100.0 * (1 + ret),
         "ret": ret}
    )  # fmt: skip


def stock_rows(ret=0.01):
    """One stock that rises 2% overnight on Oct 28 and returns `ret` on other days."""
    df = pd.DataFrame({"permno": 1, "date": DAYS, "openprc": 100.0, "ret": ret})
    df["prc"] = 100.0 * (1 + ret)
    df.loc[df["date"] == "2025-10-28", ["openprc", "prc", "ret"]] = [
        102.0,
        103.02,
        0.0302,
    ]
    return df


def test_event_returns_subtract_the_same_market_leg():
    """Abnormal legs are the stock leg minus the market's leg on the event day."""
    events = pd.DataFrame({"permno": [1], "event_date": pd.to_datetime(["2025-10-28"])})
    out = add_event_returns(events, stock_rows(), flat_market(0.001)).iloc[0]
    assert out["r_m_on"] == pytest.approx(0.0)
    assert out["r_m_id"] == pytest.approx(0.001)
    assert out["r_abn"] == pytest.approx(0.0302 - 0.001)
    assert out["r_abn_on"] == pytest.approx(0.02)
    assert out["r_abn_id"] == pytest.approx(0.01 - 0.001)


def test_drift_uses_the_next_five_trading_days_only():
    """Oct 28 event: drift compounds Oct 29 to Nov 4; an event too close to the end gets NaN."""
    events = pd.DataFrame(
        {"permno": [1, 1], "event_date": pd.to_datetime(["2025-10-28", "2025-11-03"])}
    )
    out = add_event_returns(events, stock_rows(0.01), flat_market(0.001))
    assert out["drift_5d"].iloc[0] == pytest.approx(1.01**5 - 1.001**5)
    assert np.isnan(out["drift_5d"].iloc[1])


def test_drift_handles_gaps_and_total_losses():
    """A missing day in the window makes the drift missing; a -100% day compounds to -100%."""
    events = pd.DataFrame({"permno": [1], "event_date": pd.to_datetime(["2025-10-28"])})
    gap = stock_rows()
    gap = gap[gap["date"] != pd.Timestamp("2025-10-31")]
    assert np.isnan(add_event_returns(events, gap, flat_market())["drift_5d"].iloc[0])
    wiped = stock_rows()
    wiped.loc[wiped["date"] == pd.Timestamp("2025-10-30"), "ret"] = -1.0
    out = add_event_returns(events, wiped, flat_market(0.001))
    assert out["drift_5d"].iloc[0] == pytest.approx(-1 - (1.001**5 - 1))


def test_ff12_mapping_on_known_codes():
    """Known SIC codes land in the right industry; missing codes stay missing."""
    sic = [7372, 6021, 2834, 1311, 4911, 5812, 3711, 2011, 4813, 2821, 3561, 1040, None]
    expected = ["BusEq", "Fin", "Hlth", "Enrgy", "Utils", "Shops", "Durbl", "NoDur",
                "Telcm", "Chems", "Manuf", "Other"]  # fmt: skip
    out = sic_to_ff12(sic)
    assert out.iloc[:-1].tolist() == expected
    assert pd.isna(out.iloc[-1])
    assert set(FF12_RANGES) | {"Other"} == set(FF12_INDUSTRIES)


def test_live_rows_fill_only_days_crsp_lacks():
    """CRSP wins where both exist; live rows fill the rest and are labelled."""
    crsp = pd.DataFrame({"permno": [1], "date": DAYS[:1], "ret": [0.01]})
    live = pd.DataFrame({"permno": [1, 1], "date": DAYS[:2], "ret": [0.02, 0.03]})
    out = fill_with_live(crsp, live)
    assert out["ret"].tolist() == [0.01, 0.03]
    assert out["source"].tolist() == ["crsp", "live"]


def test_live_returns_come_from_the_adjusted_close():
    """Yahoo symbols use dashes; ret is the change in the adjusted close per security."""
    assert yahoo_symbol("brk.b") == "BRK-B"
    long = pd.DataFrame(
        {"date": DAYS[:2].tolist() * 2, "symbol": ["A", "A", "B", "B"],
         "openprc": 1.0, "prc": 1.0, "adj_close": [10.0, 11.0, 20.0, 19.0]}
    )  # fmt: skip
    universe = pd.DataFrame({"permno": [1, 2], "symbol": ["A", "B"]})
    out = to_crsp_shape(long, universe)
    assert out["ret"].round(6).tolist()[1::2] == [0.1, -0.05]
    assert out["ret"].isna().tolist()[::2] == [True, True]


@pytest.fixture(scope="module")
def real_events():
    """The cleaned events with returns, built from the real pulls."""
    from settings import config

    events = pd.read_parquet(config("DATA_DIR") / "clean_events.parquet")
    if "r_cc" not in events:
        pytest.skip("clean_events.parquet was built before the return columns existed")
    return events


@pytest.mark.wrds
def test_real_legs_compound(real_events):
    """Overnight and intraday legs compound to the close-to-close return."""
    assert compounding_gap(real_events) < MAX_COMPOUND_GAP


@pytest.mark.wrds
def test_real_event_days_have_prices(real_events):
    """Nearly every event day has a close-to-close return and an open price, in each season."""
    for season, group in real_events.groupby("season"):
        assert group["r_cc"].notna().mean() >= MIN_CLOSE_SHARE, season
        assert group["r_on"].notna().mean() >= MIN_OPEN_SHARE, season


@pytest.mark.wrds
def test_real_overnight_matches_raw_prices():
    """On days with no split or distribution, r_on equals O_t / C_{t-1} - 1."""
    from pull_crsp_daily import load_crsp_daily

    gaps = overnight_vs_raw(load_crsp_daily(live=False))
    assert (gaps <= RAW_OVERNIGHT_TOL).mean() >= RAW_OVERNIGHT_SHARE


@pytest.mark.wrds
def test_real_crsp_matches_live_source():
    """Where CRSP and the live source share a day, their returns agree."""
    from pull_crsp_daily import load_crsp_daily
    from pull_live_prices import load_live_prices

    live = load_live_prices()[0]
    if live is None:
        pytest.skip("live prices not pulled")
    gaps = source_agreement(load_crsp_daily(live=False), live)
    if gaps.empty:
        pytest.skip("CRSP and the live source share no days yet")
    assert gaps.median() <= LIVE_MEDIAN_TOL
    assert (gaps <= LIVE_TOL).mean() >= LIVE_SHARE
