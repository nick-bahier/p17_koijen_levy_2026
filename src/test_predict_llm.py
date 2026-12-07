"""Unit tests for the language-model wrapper and the prediction log (run in CI, no API calls).

Each test guards one way the prediction pipeline could silently go wrong:
a prompt edited after results exist, a reply format the parser misreads, a
cost that does not add up, or a live prediction timed against the wrong open.
"""

from datetime import UTC, datetime, timedelta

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


def test_seasons_match_the_cleaned_events():
    # The prediction logs are keyed by season name, so it must be the name that
    # clean_events.py writes; a mismatch would silently select no events.
    import clean_events

    assert predict_llm.SEASONS == list(clean_events.SEASONS)


def test_events_are_joined_to_text_on_event_id(tmp_path, monkeypatch):
    monkeypatch.setattr(predict_llm, "DATA_DIR", tmp_path)
    pd.DataFrame(
        {"event_id": ["a", "b", "c"],
         "season": ["2025Q4", "2025Q4", "2026Q3"],
         "event_date": pd.to_datetime(["2025-10-30", "2025-10-31", "2026-07-20"])}
    ).to_parquet(tmp_path / "clean_events.parquet")  # fmt: skip
    pd.DataFrame(
        {"event_id": ["a", "c"], "text": ["call a", "call c"], "qa": ["", ""]}
    ).to_parquet(tmp_path / "ciq_transcripts.parquet")
    out = predict_llm.load_events_with_text("2025Q4")
    # "b" has no transcript and "c" is in the other season.
    assert out[["event_id", "text"]].values.tolist() == [["a", "call a"]]


def test_a_failed_call_does_not_lose_the_other_replies(tmp_path):
    # One event fails for good (after the wrapper's retries). The replies that were
    # paid for must still reach the log, and the failed event must be absent so the
    # next run retries it.
    def worker(event_id, text):
        if event_id == "bad":
            raise RuntimeError("server error")
        return {"event_id": event_id, "prediction": 1.0}

    path = tmp_path / "log.csv"
    tasks = [("a", ""), ("bad", ""), ("b", "")]
    predict_llm._run_parallel(tasks, worker, path, workers=1)
    assert sorted(pd.read_csv(path)["event_id"]) == ["a", "b"]


def test_live_mode_keeps_only_events_before_their_open():
    # A live log must never contain an event whose return had started to form.
    events = pd.DataFrame(
        {"event_id": ["past", "today", "future"],
         "event_date": ["2026-12-01", "2026-12-02", "2026-12-03"]}
    )  # fmt: skip
    now = pd.Timestamp("2026-12-02 14:00", tz="UTC")  # 9:00 ET, before the open
    kept = predict_llm.still_before_open(events, now)
    assert list(kept["event_id"]) == ["today", "future"]


def test_live_mode_drops_a_reply_that_returns_after_the_open(tmp_path, monkeypatch):
    # Both requests start before the open, so both pass the batch-start filter.
    # One reply comes back at 9:29 ET and one at 9:31 ET; only the first may be
    # saved, because the second arrived after the return had started to form.
    event_date = (pd.Timestamp.now(tz="UTC") + pd.Timedelta(days=7)).date().isoformat()
    opened = predict_llm.event_day_open_utc(event_date).to_pydatetime()
    events = pd.DataFrame(
        {"event_id": ["on_time", "late"],
         "event_date": [event_date, event_date],
         "text": ["returns 9:29", "returns 9:31"]}
    )  # fmt: skip
    minutes_after_open = {"returns 9:29": -1, "returns 9:31": 1}

    def fake_call_llm(model, prompt, json_output=False):
        delay = next(v for k, v in minutes_after_open.items() if prompt.endswith(k))
        return llm_client.LLMResponse(
            text='{"predicted_return_pct": 1.0}',
            model_id="m", model_version="m-1", temperature=0.0,
            input_tokens=10, output_tokens=5, cost_usd=0.0,
            requested_at_utc=opened - timedelta(minutes=1),
            returned_at_utc=opened + timedelta(minutes=delay),
        )  # fmt: skip

    monkeypatch.setattr(predict_llm, "LOG_DIR", tmp_path / "logs")
    monkeypatch.setattr(predict_llm, "load_events_with_text", lambda season: events)
    monkeypatch.setattr(llm_client, "call_llm", fake_call_llm)
    system = predict_llm.SYSTEMS[0]
    assert system.endswith("_full")
    predict_llm.predict("2026Q3", system, workers=1, live=True)

    log = predict_llm.load_log(predict_llm.log_path("2026Q3", system, live=True))
    assert list(log["event_id"]) == ["on_time"]
    # The same replies are both kept outside live mode: the check is live-only.
    predict_llm.predict("2026Q3", system, workers=1, live=False)
    log = predict_llm.load_log(predict_llm.log_path("2026Q3", system, live=False))
    assert sorted(log["event_id"]) == ["late", "on_time"]


@pytest.mark.wrds
def test_every_live_prediction_returned_before_open():
    # Validation for the update: the brief requires each live prediction to be
    # logged before the return is realized, i.e. before the event-day open.
    preds_path = predict_llm.DATA_DIR / "predictions.parquet"
    events_path = predict_llm.DATA_DIR / "clean_events.parquet"
    if not (preds_path.exists() and events_path.exists()):
        pytest.skip("predictions or clean_events not built yet; run `doit` first")
    live = pd.read_parquet(preds_path).query("live == True")
    if live.empty:
        pytest.skip("no live predictions logged yet")
    events = pd.read_parquet(events_path, columns=["event_id", "event_date"])
    live = live.merge(events, on="event_id", how="left")
    assert live["event_date"].notna().all(), "live prediction for an unknown event"
    late = live[
        ~live.apply(
            lambda r: predict_llm.returned_before_open(
                r["returned_at_utc"], r["event_date"]
            ),
            axis=1,
        )
    ]
    assert late.empty, f"{len(late)} live predictions returned after the open"
