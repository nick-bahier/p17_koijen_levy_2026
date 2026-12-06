"""Replication tests for Table 1 of Koijen and Levy (2026), with tolerances fixed in advance.

The tolerances live in tolerances.py and were committed before any of our own numbers
existed. Tests that compare our data with the paper skip until clean_events.parquet has
been built, and carry the `wrds` marker so CI skips them.

Expected interface (fixed now, implemented later in create_tables.py):
compute_table1(events) returns a dict with
  "panel_a": DataFrame, index weeks 1-6, columns paper_values.FF12_INDUSTRIES
  "panel_b": DataFrame, index weeks 1-6 and "Total", columns TABLE1_PANEL_B_COLUMNS
  "panel_c": DataFrame, index variable names, columns TABLE1_PANEL_C_COLUMNS
  "n_early", "n_late": event counts of the two halves.
"""

import pandas as pd
import pytest

import paper_values as pv
from settings import config
from tolerances import (
    COUNT_ABS_FLOOR,
    COUNT_REL_TOL,
    MIN_WEEK_N_FOR_STATS,
    R2_ABS_TOL,
    STAT_ABS_FLOOR,
    STAT_REL_TOL,
    within,
)

wrds = pytest.mark.wrds

STAT_ROWS = [
    w for w, row in pv.TABLE1_PANEL_B.items() if row[0] >= MIN_WEEK_N_FOR_STATS
]


def count_ok(ours, paper):
    """Compare an event count with the paper's under the committed count tolerance."""
    return within(ours, paper, COUNT_REL_TOL, COUNT_ABS_FLOOR)


def test_within_relative_band():
    """The 10% band accepts 930 and rejects 940 against the paper's 850."""
    assert within(930, 850, 0.10) and not within(940, 850, 0.10)


def test_count_floor_rescues_small_cells():
    """A cell of 6 may be 9 (within 3 events) but not 10."""
    assert count_ok(9, 6) and not count_ok(10, 6)


@pytest.fixture(scope="module")
def table1():
    """Our 2025Q4 Table 1, built from clean_events.parquet; skips until that file exists."""
    path = config("DATA_DIR") / "clean_events.parquet"
    if not path.exists():
        pytest.skip("clean_events.parquet not built yet")
    from create_tables import compute_table1

    events = pd.read_parquet(path)
    needed = {"price_pre", "surprise_pct", "ff12", "r_abn"}
    if not needed <= set(events.columns):
        pytest.skip(
            f"clean_events.parquet lacks {sorted(needed - set(events.columns))} (Part 1)"
        )
    return compute_table1(events[events["season"] == "2025Q4"])


@wrds
def test_total_sample_size(table1):
    """Our event count is close to the paper's 1,849."""
    assert count_ok(table1["panel_a"].to_numpy().sum(), pv.SAMPLE_SIZE)


@wrds
def test_week_totals(table1):
    """Events per reporting week follow the paper's timing (week 5 is the busiest, 850)."""
    for week, paper_n in pv.TABLE1_PANEL_A_WEEK_TOTALS.items():
        assert count_ok(table1["panel_a"].loc[week].sum(), paper_n), week


@wrds
def test_industry_totals(table1):
    """Events per Fama-French industry match (BusEq 361, Hlth 319, Fin 300, ...)."""
    totals = zip(pv.FF12_INDUSTRIES, pv.TABLE1_PANEL_A_INDUSTRY_TOTALS)
    for industry, paper_n in totals:
        assert count_ok(table1["panel_a"][industry].sum(), paper_n), industry


@wrds
def test_early_late_split(table1):
    """The median-date split gives about 1,032 early and 817 late events."""
    assert count_ok(table1["n_early"], pv.N_EARLY)
    assert count_ok(table1["n_late"], pv.N_LATE)


@wrds
def test_panel_c_descriptives(table1):
    """Price, return, surprise, coverage and dispersion distributions match Panel C."""
    for var, row in pv.TABLE1_PANEL_C.items():
        paper = dict(zip(pv.TABLE1_PANEL_C_COLUMNS, row))
        ours = table1["panel_c"].loc[var]
        assert count_ok(ours["N"], paper["N"]), (var, "N")
        for col in ["mean", "sd", "p25", "median", "p75"]:
            assert within(ours[col], paper[col], STAT_REL_TOL, STAT_ABS_FLOOR[var]), (
                var,
                col,
            )


@wrds
@pytest.mark.parametrize("week", STAT_ROWS)
def test_panel_b_weekly_statistics(table1, week):
    """Weekly return and surprise statistics match for weeks with at least 200 events."""
    paper = dict(zip(pv.TABLE1_PANEL_B_COLUMNS, pv.TABLE1_PANEL_B[week]))
    ours = table1["panel_b"].loc[week]
    for col in ["r_mean", "r_med", "r_sd", "s_mean", "s_med", "s_sd"]:
        floor = STAT_ABS_FLOOR["r_abn" if col.startswith("r") else "surprise_pct"]
        assert within(ours[col], paper[col], STAT_REL_TOL, floor), (week, col)


@wrds
@pytest.mark.parametrize("week", STAT_ROWS)
def test_panel_b_r2(table1, week):
    """The surprise-return R2 is within 0.02 of the paper's for the same rows."""
    paper_r2 = pv.TABLE1_PANEL_B[week][-1]
    assert abs(table1["panel_b"].loc[week, "r2"] - paper_r2) <= R2_ABS_TOL, week
