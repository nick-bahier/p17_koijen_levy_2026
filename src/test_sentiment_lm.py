"""Check hand-counted scores and matched samples for the sentiment comparison."""

import numpy as np
import pandas as pd
import pytest

from sentiment_lm import RETURNS, SECTIONS, compare, score_calls


def test_hand_counted_sections(capsys):
    """Two positive and one negative word give a full-call tone of one third."""
    events = pd.DataFrame({"event_id": [1, 2, 3, 4]})
    calls = pd.DataFrame(
        {
            "event_id": [1, 2, 3],
            "text": [
                "Gain, GAIN.\nQuestions and Answers\nLoss.",
                "We discussed Q&A during the call. Gain.",
                "unchanged",
            ],
            "prepared": [None, None, "gain loss"],
            "qa": [None, None, "retired"],
        }
    )
    dictionary = pd.DataFrame(
        {
            "Word": ["GAIN", "LOSS", "RETIRED"],
            "Positive": [2009, 0, -2020],
            "Negative": [0, 2009, 0],
        }
    )
    scores = score_calls(events, calls, dictionary).set_index("event_id")
    assert "Missing Q&A text in 1 of 3 matched calls." in capsys.readouterr().out
    np.testing.assert_allclose(scores.loc[1], [1 / 3, 1, -1])
    assert scores.loc[2, "full"] == 1 and scores.loc[2, ["prepared", "qa"]].isna().all()
    assert scores.loc[3, "prepared"] == 0 and np.isnan(scores.loc[3, "qa"])
    assert scores.loc[4].isna().all()


@pytest.mark.parametrize(
    "number,expected",
    [("baseline", {"all": 30}), (2, {"all": 30}), (5, {"early": 16, "late": 14}), (6, {"late": 14})],
)
def test_matched_events(monkeypatch, number, expected):
    """A missing leg or score excludes the same event from every fit in its panel."""
    monkeypatch.setattr("regression.N_BOOTSTRAP", 8)
    rng = np.random.default_rng(100)
    ids = np.arange(32)
    events = pd.DataFrame(
        {
            "event_id": ids,
            "season": "2025Q4",
            "half": np.where(ids < 16, "early", "late"),
            **{key: rng.normal(size=32) for key in [*RETURNS, "surprise_pct"]},
        }
    )
    events.loc[30, "r_abn_on"] = np.nan
    scores = pd.DataFrame(
        {"event_id": ids, **{s: rng.uniform(-1, 1, 32) for s in SECTIONS}}
    )
    scores.loc[31, "qa"] = np.nan
    systems = [
        "gemini_full",
        "gpt5nano_full",
        "gemini_summary",
        "gpt5nano_summary",
        "gemini_gepa_mse",
        "gemini_gepa_mse_minus_cov",
    ]
    predictions = pd.concat(
        [
            pd.DataFrame(
                {
                    "event_id": ids,
                    "system": m,
                    "prediction": rng.normal(size=32),
                    "season": "2025Q4",
                    "live": False,
                }
            )
            for m in systems
        ]
    )
    result = compare(
        events, scores, None if number == "baseline" else pd.concat([predictions, predictions.assign(live=True)]), number
    )
    assert result.groupby("half").n.first().to_dict() == expected
    assert result.groupby("half").n.nunique().eq(1).all()
    assert set(result["return"]) == set(RETURNS)
    assert {"full", "prepared", "qa", "qa + surprise_pct"}.issubset(result.signals)
