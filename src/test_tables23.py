"""Tests of the Tables 2-3 step on synthetic events with a known answer (no data needed)."""

import numpy as np
import pandas as pd
import pytest

import tables23
from tables23 import SPECS, SYSTEMS, ranked_sample, regression_results
from test_replication_tables23 import not_complementary


def make_inputs(n=300, seed=0):
    """Events whose return depends on the surprise and on a separate 'call' signal.

    Full-transcript predictions see the call signal clearly, summary predictions see it
    with more noise, so Table 3's model R² should be below Table 2's.
    """
    rng = np.random.default_rng(seed)
    surprise, call = rng.normal(size=n), rng.normal(size=n)
    events = pd.DataFrame(
        {
            "event_id": [f"e{i}" for i in range(n)],
            "season": "2025Q4",
            "surprise_pct": surprise,
            "r_abn": 0.5 * surprise + 0.5 * call + rng.normal(size=n),
        }
    )
    noise = {"full": 0.3, "summary": 1.5}
    predictions = pd.concat(
        pd.DataFrame(
            {
                "event_id": events["event_id"],
                "season": "2025Q4",
                "live": False,
                "system": system,
                "prediction": call + noise[system.split("_")[1]] * rng.normal(size=n),
            }
        )
        for system in SYSTEMS
    )
    return events, predictions.reset_index(drop=True)


def test_results_have_every_cell_the_replication_tests_read():
    results = regression_results(*make_inputs())
    assert list(zip(results["table"], results["spec"])) == [
        (table, spec) for table in ("2", "3") for spec in SPECS
    ]
    needed = ["alpha", "r2", "r2_lo", "r2_hi", "n"]
    assert results[needed].notna().all().all()
    by_spec = results.set_index(["table", "spec"])
    assert np.isnan(by_spec.loc[("2", "baseline"), "llm"])  # no model in the baseline
    assert np.isnan(by_spec.loc[("2", "gemini"), "s"])  # no surprise in the model-only


def test_known_structure_is_recovered():
    by_spec = regression_results(*make_inputs()).set_index(["table", "spec"])
    # The baseline uses the same events and regressors in both tables.
    assert by_spec.loc[("2", "baseline"), "r2"] == by_spec.loc[("3", "baseline"), "r2"]
    for model in ("gemini", "gpt5nano"):
        # The surprise and the call signal are independent, so each adds to the other.
        for table in ("2", "3"):
            cells = by_spec.loc[table]
            assert not_complementary(
                cells.loc["baseline"], cells.loc[model], cells.loc[f"{model}+s"]
            ) is None  # fmt: skip
        # Noisier summary predictions explain less than full-transcript predictions.
        assert by_spec.loc[("3", model), "r2"] < by_spec.loc[("2", model), "r2"]
    for lo, r2, hi in by_spec[["r2_lo", "r2", "r2_hi"]].itertuples(index=False):
        assert lo <= r2 <= hi


def test_every_column_uses_the_same_events():
    events, predictions = make_inputs()
    # One system misses one event, another event has no surprise, and there is a live
    # prediction and an update-season event that must not enter the replication.
    predictions = predictions[
        ~((predictions["system"] == "gpt5nano_summary") & (predictions["event_id"] == "e0"))
    ]  # fmt: skip
    events.loc[events["event_id"] == "e1", "surprise_pct"] = np.nan
    live = predictions[predictions["event_id"] == "e2"].assign(live=True, prediction=99)
    other = events.iloc[[3]].assign(event_id="u1", season="2026Q3")
    sample = ranked_sample(
        pd.concat([events, other]), pd.concat([predictions, live]), "2025Q4"
    )
    assert len(sample) == len(events) - 2
    assert not {"e0", "e1", "u1"} & set(sample.index)
    assert (sample[SYSTEMS] != 99).all().all()
    results = regression_results(events, predictions)
    assert (results["n"] == len(events) - 2).all()


def test_ranks_are_taken_before_events_are_dropped():
    events, predictions = make_inputs(n=50)
    full = ranked_sample(events, predictions)
    fewer = ranked_sample(events, predictions[predictions["event_id"] != "e0"])
    # Dropping an unscored event must not change the other events' ranks.
    pd.testing.assert_series_equal(fewer["return_rank"], full["return_rank"].drop("e0"))


@pytest.mark.parametrize("season", ["2025Q4", "2026Q3"])
def test_build_writes_results_and_tables(tmp_path, monkeypatch, season):
    events, predictions = make_inputs()
    data, output = tmp_path / "data", tmp_path / "out"
    data.mkdir()
    events.assign(season=season).to_parquet(data / "clean_events.parquet")
    predictions.assign(season=season).to_parquet(data / "predictions.parquet")
    paths = {"DATA_DIR": data, "OUTPUT_DIR": output}
    monkeypatch.setattr(tables23, "config", paths.__getitem__)
    tables23.build(season)
    folder = output if season == "2025Q4" else output / season
    saved = pd.read_parquet(folder / tables23.RESULTS_FILE)
    assert len(saved) == 2 * len(SPECS)
    for table in ("2", "3"):
        latex = (folder / f"table{table}.tex").read_text()
        assert r"\begin{table}" in latex and f"Table {table}, {season}" in latex
        assert f"{len(events):,} events" in latex
