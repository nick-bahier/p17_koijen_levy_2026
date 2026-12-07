"""Unit tests for the table builders, on the synthetic fixture and hand-built inputs (run in CI)."""

import numpy as np
import pandas as pd
import pytest

import paper_values as pv
from create_tables import (
    build_funnel_table,
    build_lag_table,
    build_split_check,
    clip_to_quantiles,
    compute_table1,
    percentile_rank,
    save_table,
    scorecard_group,
    summarize_scorecard,
    table1_scorecard,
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


def test_table1_winsorizes_returns_for_statistics_but_ranks_raw_returns(events):
    """One extreme return must not move Panel B's mean or SD, and must not change the R2."""
    raw = events["r_abn"].to_numpy().copy()
    raw[0] = 10.0
    extreme = events.assign(r_abn=raw)
    t1 = compute_table1(extreme)
    plain = compute_table1(events)
    assert (
        abs(
            t1["panel_b"].loc["Total", "r_mean"]
            - plain["panel_b"].loc["Total", "r_mean"]
        )
        < 0.01
    )
    assert t1["panel_b"].loc["Total", "r_sd"] < 0.2
    assert t1["panel_b"].loc["Total", "r2"] == pytest.approx(
        plain["panel_b"].loc["Total", "r2"], abs=0.02
    )


def test_clip_to_quantiles_clips_both_tails():
    """The 1st and 99th percentiles of 1..101 are 2 and 100, so 1 and 101 are clipped."""
    clipped = clip_to_quantiles(
        pd.Series(range(1, 102), dtype=float), limits=(0.01, 0.99)
    )
    assert clipped.min() == 2.0 and clipped.max() == 100.0


def paper_table1():
    """A Table 1 built from the paper's own published numbers, in compute_table1's layout."""
    panel_a = pd.DataFrame(pv.TABLE1_PANEL_A, index=pv.FF12_INDUSTRIES).T
    panel_b = pd.DataFrame(pv.TABLE1_PANEL_B, index=pv.TABLE1_PANEL_B_COLUMNS).T
    panel_c = pd.DataFrame(pv.TABLE1_PANEL_C, index=pv.TABLE1_PANEL_C_COLUMNS).T
    return {
        "panel_a": panel_a.astype(int),
        "panel_b": panel_b.astype(float),
        "panel_c": panel_c.astype(float),
        "n_early": pv.N_EARLY,
        "n_late": pv.N_LATE,
    }


def test_scorecard_is_perfect_on_the_papers_own_numbers():
    """Feeding the paper's numbers back in must put every compared cell within tolerance."""
    card = table1_scorecard(paper_table1())
    assert card["Within tolerance"].all()
    assert len(card) > 50


def test_scorecard_flags_cells_far_from_the_paper():
    """Doubling one week's events fails that week's count (and the totals it feeds), not others."""
    table1 = paper_table1()
    table1["panel_a"].loc[5] = table1["panel_a"].loc[5] * 2
    card = table1_scorecard(table1)
    missed = set(card.loc[~card["Within tolerance"], "Row"])
    assert "Week 5" in missed and "Total" in missed
    assert "Week 4" not in missed


def test_scorecard_groups_and_summary_add_up():
    """Cells fall in the right family, and the summary's all-cells row is the sum of the rest."""
    assert scorecard_group("Week 5", "N") == "Event counts"
    assert scorecard_group("3", "s_sd") == "Surprise statistics"
    assert scorecard_group("price", "median") == "Price statistics"
    assert scorecard_group("5", "r_mean") == "Return statistics"
    assert scorecard_group("coverage", "mean") == "Coverage and dispersion"
    assert scorecard_group("Total", "r2") == "R2 on percentile ranks"
    card = table1_scorecard(paper_table1())
    summary = summarize_scorecard(card)
    assert summary.loc["All cells", "Cells"] == len(card)
    assert summary.drop("All cells")["Cells"].sum() == len(card)


def test_split_check_drops_flagged_events_from_the_second_row():
    """Row 2 drops flagged events; row 3 keeps events priced at least $5, flagged or not."""
    ev = pd.DataFrame(
        {
            "surprise_pct": [1.0, 3.0, 100.0, -100.0],
            "price_pre": [50.0, 20.0, 4.99, 5.0],
        }
    )
    flagged = pd.Series([False, False, True, True])
    table = build_split_check(ev, flagged)
    assert table["Events"].tolist() == [4, 2, 3]
    assert table.loc["No later split", "Surprise SD"] == pytest.approx(1.4142135)
    assert table.iloc[2]["Surprise SD"] == pytest.approx(
        pd.Series([1.0, 3.0, -100.0]).std()
    )


def test_save_table_escapes_dollar_signs(tmp_path):
    """A dollar sign in a caption or label is written as \\$, so LaTeX does not enter math mode."""
    path = tmp_path / "t.tex"
    table = pd.DataFrame({"Gap ($)": [1.0]}, index=["Price at least $5"])
    save_table(table, path, caption="Within $0.05.", label="tab:x")
    text = path.read_text()
    assert "Within \\$0.05" in text and "Price at least \\$5" in text
    assert "Gap (\\$)" in text and text.replace("\\$", "").count("$") == 0
