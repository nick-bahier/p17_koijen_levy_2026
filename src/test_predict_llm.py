"""Unit tests for the language-model wrapper and the prediction log (run in CI, no API calls).

Each test guards one way the prediction pipeline could silently go wrong:
a prompt edited after results exist, a reply format the parser misreads, a
cost that does not add up, or a live prediction timed against the wrong open.
"""

from datetime import UTC, datetime

import pandas as pd
import pytest

import llm_client
import predict_llm

# Frozen prompts. Changing a prompt after predictions exist would make the
# replication, the update and the GEPA comparison use different instructions
# without anyone noticing. To change one on purpose, add a new version
# (predict_v2.txt) rather than editing v1, and add its hash here.
FROZEN_PROMPT_SHA256 = {
    "predict_v1": "8b9bb6ee6253783d0650d42a47e928874ac6fdb8c41532e3541543d1b2dfd7e2",
    "summarize_v1": "0aceda21c37d3393555dbce052c5d6a26ee419c59d6917dfdcc2787c56937127",
}


@pytest.mark.parametrize("prompt_id,sha", FROZEN_PROMPT_SHA256.items())
def test_prompts_are_frozen(prompt_id, sha):
    assert llm_client.prompt_sha256(prompt_id) == sha


@pytest.mark.parametrize(
    "reply,expected",
    [
        ('{"predicted_return_pct": 2.5}', 2.5),
        ('```json\n{"predicted_return_pct": -1.25}\n```', -1.25),
        ('Here is my answer: {"predicted_return_pct": 0}', 0.0),
        ('{"predicted_return_pct": "3.1"}', 3.1),
        ("predicted_return_pct: -4", -4.0),
        ("I cannot predict this.", None),
    ],
)
def test_parse_prediction(reply, expected):
    assert llm_client.parse_prediction(reply) == expected


def test_cost_uses_list_prices():
    # One million input and one million output tokens cost exactly the two list prices.
    for key, m in llm_client.MODELS.items():
        assert llm_client.cost_usd(key, 1_000_000, 1_000_000) == pytest.approx(
            m["usd_per_m_input"] + m["usd_per_m_output"]
        )


def test_prompt_keeps_json_braces_and_document_kind():
    prompt = llm_client.load_prompt("predict_v1")
    filled = predict_llm.build_prompt(prompt, "summary", "TEXT")
    assert '{"predicted_return_pct": <number>}' in filled
    assert "Earnings call summary:" in filled and filled.endswith("TEXT")


@pytest.mark.parametrize(
    "event_date,open_utc",
    [
        ("2025-10-30", "2025-10-30 13:30"),  # daylight time, UTC-4
        ("2025-11-03", "2025-11-03 14:30"),  # standard time, UTC-5
    ],
)
def test_event_day_open_handles_daylight_saving(event_date, open_utc):
    assert predict_llm.event_day_open_utc(event_date) == pd.Timestamp(
        open_utc, tz="UTC"
    )


def test_returned_before_open():
    before = datetime(2025, 11, 3, 14, 29, tzinfo=UTC)
    after = datetime(2025, 11, 3, 14, 31, tzinfo=UTC)
    assert predict_llm.returned_before_open(before, "2025-11-03")
    assert not predict_llm.returned_before_open(after, "2025-11-03")


def test_log_row_holds_metadata_not_text():
    r = llm_client.LLMResponse(
        text="a long summary that must not be logged",
        model_id="m", model_version="m-1", temperature=0.0,
        input_tokens=10, output_tokens=5, cost_usd=0.0,
        requested_at_utc=datetime(2025, 11, 3, tzinfo=UTC),
        returned_at_utc=datetime(2025, 11, 3, tzinfo=UTC),
    )  # fmt: skip
    row = predict_llm.log_row(
        "e1", "gemini_full", "predict_v1", "full_transcript", r, 1.0
    )
    assert r.text not in map(str, row.values())
    assert row["prompt_sha256"] == FROZEN_PROMPT_SHA256["predict_v1"]


def test_build_tables_from_empty_logs(tmp_path, monkeypatch):
    # A clean clone with no logs yet must still produce the tidy tables, so doit runs.
    monkeypatch.setattr(predict_llm, "LOG_DIR", tmp_path / "logs")
    monkeypatch.setattr(predict_llm, "DATA_DIR", tmp_path / "data")
    predict_llm.build_tables()
    assert pd.read_parquet(tmp_path / "data" / "predictions.parquet").empty
