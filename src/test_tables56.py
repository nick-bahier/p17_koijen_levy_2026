"""Synthetic checks for sample selection, prompt training and replication criteria."""

import numpy as np
import pandas as pd
import pytest

from gepa import optimize, score, training_set
from paper_values import TABLE5, TABLE6
from table56_checks import check_replication
from tables56 import LOSSES, table5, table6


def sample():
    """Make two halves with known joint regression coefficients."""
    i = np.arange(40)
    surprise = ((i * 7) % 40 + 1) / 40
    response = (i + 1) / 40
    events = pd.DataFrame(
        {
            "event_id": i,
            "season": "2025Q4",
            "half": np.where(i < 20, "early", "late"),
            "surprise_pct": surprise,
            "r_abn": response,
        }
    )
    baseline = (response - 0.25 * surprise) / 2
    predictions = pd.concat(
        [
            pd.DataFrame(
                {
                    "event_id": i,
                    "season": "2025Q4",
                    "live": False,
                    "system": system,
                    "prediction": baseline,
                }
            )
            for system in [
                "gemini_summary",
                "gpt5nano_summary",
                "gemini_gepa_mse",
                "gemini_gepa_mse_minus_cov",
            ]
        ]
    )
    return events, predictions


@pytest.mark.parametrize("season", ["2025Q4", "2026Q3"])
def test_tables_use_matched_events(monkeypatch, season):
    """Both tables use quarter ranks and keep retrospective and live rows separate."""
    monkeypatch.setattr("regression.N_BOOTSTRAP", 30)
    events, predictions = sample()
    events["season"] = season
    predictions["season"] = season
    predictions = predictions.loc[
        ~((predictions.event_id == 39) & (predictions.system == "gemini_gepa_mse"))
    ]
    predictions = pd.concat(
        [
            predictions,
            predictions.assign(live=True, prediction=0),
            predictions.assign(season="2026Q4", prediction=0),
        ]
    )
    a, b = table5(events, predictions, season), table6(events, predictions, season)
    assert len(a) == 4 and len(b) == 6
    assert a.n.eq(20).all() and b.n.eq(19).all()
    np.testing.assert_allclose(a.llm, 2)
    np.testing.assert_allclose(b.loc["mse+s", ["llm", "s"]], [2, 0.25])


@pytest.mark.parametrize("loss", LOSSES)
def test_prompt_training_never_sees_late_events(loss):
    """Changing late returns and text cannot change any optimizer input."""
    events, _ = sample()
    summaries = events[["event_id"]].assign(summary=events.event_id.astype(str))
    early = training_set(events, summaries)
    events.loc[events.half == "late", "r_abn"] = 999
    summaries.loc[summaries.event_id >= 20, "summary"] = "late"
    pd.testing.assert_frame_equal(early, training_set(events, summaries))
    targets = early.set_index("summary").target

    def predict(prompt, summary):
        """Make the revised prompt exactly match each early residual."""
        assert summary in targets
        return targets[summary] if prompt == "revised" else 0

    def reflect(prompt, feedback, objective):
        """Check that feedback excludes late text and uses the chosen loss."""
        assert "late" not in feedback and objective == loss
        return "revised"

    assert optimize(early, loss, 2, 4, predict, reflect) == "revised"
    y = np.array([1.0, 2.0, 3.0])
    expected = 0 if loss == "mse" else np.var(y)
    assert score(y, y, loss).mean() == pytest.approx(expected)


def test_precommitted_criteria():
    """The published values pass and a reversed ordering fails."""
    a = pd.DataFrame.from_dict(TABLE5, orient="index")
    b = pd.DataFrame.from_dict(TABLE6, orient="index")
    assert all(check_replication(a, b).values())
    b.loc["mse", "r2"] = b.loc["baseline", "r2"]
    assert not check_replication(a, b)["Table 6 mse R² exceeds baseline"]


def test_holdout_uses_one_third():
    events, _ = sample()
    early = training_set(events, events[["event_id"]].assign(summary=events.event_id))
    calls = []

    def predict(prompt, summary):
        calls.append(summary)
        return 0

    optimize(early, "mse", 1, 2, predict, lambda *args: "same")
    holdout = len(early) // 3
    assert len(calls) == holdout + 4
    assert set(calls[:holdout]).isdisjoint(calls[holdout:])
