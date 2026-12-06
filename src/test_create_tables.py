"""Unit tests for the table builders, on the synthetic fixture and hand-built inputs (run in CI)."""

import numpy as np
import pandas as pd
import pytest

import paper_values as pv
from create_tables import (
    build_funnel_table,
    build_lag_table,
    compute_table1,
    percentile_rank,
    save_table,
)
from synthetic_events import make_synthetic_events


@pytest.fixture(scope="module")
def events():
    """The synthetic 2025Q4 events."""
    return make_synthetic_events(n=400)


def test_lag_table_known_answer():
    """Medians, shares and the 'all' row come out right on a four-call example."""
    ev = pd.DataFrame(
        {
            "event_id": list("abcd"),
            "season": ["2025Q4"] * 4,
            "session": ["pre_open", "pre_open", "post_close", "intraday"],
            "transcript_lag_hours": [1.0, 3.0, 2.0, 30.0],
            "transcript_ready_before_open": [True, False, True, True],
        }
    )
    table = build_lag_table(ev, "2025Q4")
    assert table.loc["pre_open", "Calls"] == 2
    assert table.loc["pre_open", "Median lag (h)"] == 2.0
    assert table.loc["pre_open", "Ready before open"] == 0.5
    assert table.loc["all", "Within 24h"] == 0.75


def test_funnel_table_keeps_step_order_and_sums_weeks():
    """Counts are summed over weeks and steps stay in pipeline order, not alphabetical."""
    funnel = pd.DataFrame(
        {
            "step": ["zeta", "zeta", "alpha"],
            "season": ["2025Q4"] * 3,
            "week_of": pd.to_datetime(["2025-10-06", "2025-10-13", "2025-10-06"]),
            "n": [5, 7, 10],
        }
    )
    table = build_funnel_table(funnel)
    assert list(table.index) == ["zeta", "alpha"]
    assert table.loc["zeta", "2025Q4"] == 12


def test_table1_shapes_and_counts_on_synthetic_events(events):
    """Panels have the paper's layout and the counts add up to the number of events."""
    t1 = compute_table1(events)
    assert list(t1["panel_a"].columns) == pv.FF12_INDUSTRIES
    assert list(t1["panel_a"].index) == [1, 2, 3, 4, 5, 6]
    assert t1["panel_a"].to_numpy().sum() == len(events)
    assert list(t1["panel_b"].index) == [1, 2, 3, 4, 5, 6, "Total"]
    assert list(t1["panel_b"].columns) == pv.TABLE1_PANEL_B_COLUMNS
    assert list(t1["panel_c"].columns) == pv.TABLE1_PANEL_C_COLUMNS
    assert t1["panel_b"].loc["Total", "N"] == len(events)
    assert t1["n_early"] + t1["n_late"] == len(events)
    assert 0 <= t1["panel_b"].loc["Total", "r2"] <= 1


def test_table1_r2_is_one_when_returns_are_monotone_in_surprise(events):
    """Percentile-rank R2 is 1 when returns are an increasing function of the surprise."""
    ev = events.assign(r_abn=events["surprise_pct"] * 0.01)
    assert compute_table1(ev)["panel_b"].loc["Total", "r2"] == pytest.approx(1.0)


def test_percentile_rank_runs_from_one_over_n_to_one():
    """Eq. 8: the most negative value gets 1/N and the largest gets 1."""
    ranks = percentile_rank(pd.Series([-2.0, 5.0, 0.0, 9.0]))
    assert ranks.tolist() == [0.25, 0.75, 0.5, 1.0]


def test_save_table_writes_caption_and_label(tmp_path):
    """The LaTeX file carries the caption and label that the report refers to."""
    path = tmp_path / "t.tex"
    save_table(pd.DataFrame({"a": [1.0]}), path, caption="A caption.", label="tab:x")
    text = path.read_text()
    assert "A caption." in text and "tab:x" in text and np.isfinite(1.0)
