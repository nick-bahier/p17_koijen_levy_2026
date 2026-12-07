"""Tests for the overnight/intraday extension, on synthetic events (no WRDS, no model calls)."""

import numpy as np
import pandas as pd
import pytest

pytest.importorskip("regression", reason="needs Part 4's regression module (PR #5)")

from extension_legs import RETURNS, TABLES, leg_table, ranked_sample

SYSTEMS = ["gemini_full", "gpt5nano_full"]


@pytest.fixture(autouse=True)
def few_draws(monkeypatch):
    """Keep the bootstrap small; the intervals are not what these tests check."""
    monkeypatch.setattr("regression.N_BOOTSTRAP", 20)


def synthetic(n=200, seed=0):
    """Events whose gemini_full prediction is exactly the overnight return."""
    rng = np.random.default_rng(seed)
    events = pd.DataFrame(
        {
            "event_id": [f"e{i}" for i in range(n)],
            "season": "2025Q4",
            "session": np.where(np.arange(n) % 4 == 0, "intraday", "post_close"),
            "half": np.where(np.arange(n) < n // 2, "early", "late"),
            **{col: rng.normal(size=n) for col in [*RETURNS.values(), "surprise_pct"]},
        }
    )
    predictions = pd.concat(
        [
            pd.DataFrame(
                {"event_id": events["event_id"], "system": "gemini_full",
                 "prediction": events["r_abn_on"].rank(pct=True)}
            ),
            pd.DataFrame(
                {"event_id": events["event_id"], "system": "gpt5nano_full",
                 "prediction": rng.normal(size=n)}
            ),
        ]
    ).assign(season="2025Q4", live=False)  # fmt: skip
    return events, predictions


def test_a_signal_shows_up_only_on_its_own_leg():
    """A prediction equal to the overnight return explains it fully and the intraday leg not at all."""
    events, predictions = synthetic()
    out = leg_table(events, predictions, 2)
    cell = out[(out["calls"] == "all calls") & (out["signals"] == "gemini_full")]
    r2 = cell.set_index("return")["r2"]
    assert r2["overnight"] == pytest.approx(1.0)
    assert r2["intraday"] < 0.05


def test_every_cell_of_a_table_uses_the_same_events():
    """An event missing one return or one system's prediction leaves every cell."""
    events, predictions = synthetic()
    events.loc[3, "drift_5d"] = np.nan
    predictions = predictions[
        ~(
            (predictions["event_id"] == "e5")
            & (predictions["system"] == "gpt5nano_full")
        )
    ]
    out = leg_table(events, predictions, 2)
    assert out.loc[out["calls"] == "all calls", "n"].eq(198).all()
    assert out.groupby("calls")["n"].nunique().eq(1).all()


def test_ranks_come_from_the_whole_season_before_splitting():
    """A call's rank is its place among all calls, not among its own session."""
    events, predictions = synthetic()
    ranked = ranked_sample(events, predictions, SYSTEMS)
    expected = events.set_index("event_id")["r_abn"].rank(pct=True)
    pd.testing.assert_series_equal(
        ranked["r_abn"], expected.loc[ranked.index], check_names=False
    )


def test_calls_are_split_by_trading_hours():
    """The two groups partition all calls; a group under 30 events is left out."""
    events, predictions = synthetic()
    n = leg_table(events, predictions, 2).groupby("calls")["n"].first()
    assert n["outside trading hours"] + n["during trading hours"] == n["all calls"]
    small = leg_table(events.head(100), predictions, 2)
    assert "during trading hours" not in set(small["calls"])


def test_table_layout():
    """Table 5 has both halves, Table 6 the late half only, and every return each time."""
    events, predictions = synthetic()
    for number, systems in [(5, TABLES[5][0]), (6, TABLES[6][0])]:
        renamed = predictions.assign(
            system=predictions["system"].map(dict(zip(SYSTEMS, systems)))
        )
        if len(systems) == 3:  # Table 6 has a third system
            renamed = pd.concat(
                [
                    renamed,
                    renamed[renamed["system"] == systems[0]].assign(system=systems[2]),
                ]
            )
        out = leg_table(events, renamed, number)
        assert set(out["half"]) == set(TABLES[number][1])
        assert set(out["return"]) == set(RETURNS)


def test_latex_has_caption_and_label(tmp_path):
    """The table is a float with a caption that carries the event counts, and a label."""
    from extension_legs import to_latex

    events, predictions = synthetic()
    out = leg_table(events, predictions, 2)
    path = tmp_path / "t.tex"
    to_latex(out, path, 2)
    tex = path.read_text()
    assert "\\caption{Table 2 rerun" in tex and "all calls N = 200" in tex
    assert "\\label{tab:extension_legs_table2_2025Q4}" in tex


def test_a_partial_prediction_run_still_writes_its_table(tmp_path):
    """With fewer matched events than MIN_EVENTS, no cell is reported but the table is written."""
    from extension_legs import COLUMNS, MIN_EVENTS, to_latex

    events, predictions = synthetic()
    few = predictions[predictions["event_id"].isin(events["event_id"].head(12))]
    out = leg_table(events, few, 2)
    assert out.empty and list(out.columns) == COLUMNS
    assert out.attrs["matched"] == 12 < MIN_EVENTS
    path = tmp_path / "t.tex"
    to_latex(out, path, 2)
    tex = path.read_text()
    assert "matched events = 12" in tex and "\\begin{tabular}" in tex
