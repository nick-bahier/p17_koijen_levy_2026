"""Tests for the week-by-week extension tracker, on synthetic events."""

import numpy as np
import pandas as pd
import pytest

from extension_by_week import RETURNS, r2_by_week


@pytest.fixture(autouse=True)
def few_draws(monkeypatch):
    """Keep the bootstrap small; the intervals are not what these tests check."""
    monkeypatch.setattr("regression.N_BOOTSTRAP", 20)


def synthetic(n=240, seed=0):
    """Two seasons of events spread over six weeks, with returns drawn at random."""
    rng = np.random.default_rng(seed)
    return pd.DataFrame(
        {
            "event_id": [f"e{i}" for i in range(n)],
            "season": np.where(np.arange(n) < n // 2, "2025Q4", "2026Q3"),
            "week": np.tile(np.repeat(np.arange(1, 7), n // 12), 2),
            **{col: rng.normal(size=n) for col in [*RETURNS.values(), "surprise_pct"]},
        }
    )


def test_each_week_uses_every_event_so_far():
    """The sample grows week by week, and weeks with under 30 events so far are left out."""
    out = r2_by_week(synthetic())
    n = out[out["return"] == "overnight"].groupby(["season", "week"])["n"].first()
    assert n.loc["2025Q4"].tolist() == [40, 60, 80, 100, 120]
    assert 1 not in n.loc["2026Q3"].index


def test_a_model_appears_once_it_has_predictions():
    """A model that predicts the overnight return explains that leg and not the others."""
    events = synthetic()
    preds = pd.DataFrame(
        {"event_id": events["event_id"], "system": "gemini_full",
         "prediction": events["r_abn_on"], "live": False}
    )  # fmt: skip
    out = r2_by_week(events, preds)
    model = out[out["signal"] == "gemini_full"].groupby("return")["r2"].min()
    assert model["overnight"] > 0.8
    assert model.drop("overnight").max() < 0.1
    assert set(out["signal"]) == {"surprise_pct", "gemini_full"}
