"""Tests of the transcript-text pull: the pure assembly logic in CI, the real pull with WRDS."""

import pandas as pd
import pytest

from pull_transcript_text import (
    EVENTS_FILE,
    OUTPUT_FILE,
    assemble_transcripts,
    attach_to_events,
    earliest_version,
    load_transcript_text,
)


def make_versions():
    """Call 1 has a preliminary and a later edited version; call 2 has one version."""
    return pd.DataFrame(
        {
            "keydevid": [1, 1, 2],
            "companyid": [10, 10, 20],
            "transcript_id": [101, 100, 200],
            "transcript_version": ["Edited Copy", "Spellchecked Copy", "Edited Copy"],
            "created_utc": pd.to_datetime(
                ["2025-10-30 20:00", "2025-10-30 15:00", "2025-10-31 12:00"]
            ),
        }
    )


def make_components():
    """Transcript 100, deliberately out of order and with an empty section marker."""
    return pd.DataFrame(
        {
            "transcript_id": [100, 100, 100, 100, 100, 200],
            "componentorder": [3, 0, 1, 2, 4, 0],
            "transcriptcomponenttypeid": [3, 5, 1, 2, 4, 2],
            "speaker": ["Ann Lee", None, "Operator", "Bo Chen", "Bo Chen", "Cy Diaz"],
            "speaker_type": ["Analysts", None, "Operator", "Executives", "Executives", None],
            "componenttext": [
                "What about margins?", None, "Welcome.", "Revenue grew.",
                "They improved.", "A short update.",
            ],
        }
    )  # fmt: skip


def test_earliest_version_is_the_one_created_first():
    # The edited copy of call 1 has the higher id but was created five hours later.
    chosen = earliest_version(make_versions()).set_index("keydevid")
    assert chosen.loc[1, "transcript_id"] == 100
    assert chosen.loc[1, "transcript_version"] == "Spellchecked Copy"
    assert chosen.loc[2, "transcript_id"] == 200


def test_assemble_orders_components_and_splits_sections():
    out = assemble_transcripts(make_components()).set_index("transcript_id")
    call = out.loc[100]
    assert call["prepared"] == "Welcome.\n\nRevenue grew."
    assert call["qa"] == "What about margins?\n\nThey improved."
    assert call["text"] == (
        "Presentation\n\nOperator (Operator): Welcome.\n\n"
        "Bo Chen (Executives): Revenue grew.\n\n"
        "Question and Answer\n\nAnn Lee (Analysts): What about margins?\n\n"
        "Bo Chen (Executives): They improved."
    )
    # A call with no Q&A has no Q&A heading, and a speaker with no role has no brackets.
    assert out.loc[200, "text"] == "Presentation\n\nCy Diaz: A short update."
    assert out.loc[200, "qa"] == ""


def test_attach_to_events_keys_text_by_event_id():
    events = pd.DataFrame(
        {"event_id": ["a", "b", "c"], "keydevid": [1, 2, 3], "companyid": [10, 20, 30]}
    )
    out = attach_to_events(
        events, make_versions(), assemble_transcripts(make_components())
    )
    # Event "c" has no transcript and is left out; "a" gets its earliest version.
    assert out["event_id"].tolist() == ["a", "b"]
    assert out["transcript_id"].tolist() == [100, 200]
    assert out.loc[0, "text"].startswith("Presentation")


def test_pull_output_feeds_the_prediction_loader(tmp_path, monkeypatch):
    # The pull and the prediction step are written separately; this passes the
    # pull's own output file to the loader so a change in either's columns fails here.
    import predict_llm

    events = pd.DataFrame(
        {"event_id": ["a", "b", "c"], "keydevid": [1, 2, 3], "companyid": [10, 20, 30],
         "season": ["2025Q4", "2025Q4", "2025Q4"],
         "event_date": pd.to_datetime(["2025-10-30", "2025-10-31", "2025-11-03"])}
    )  # fmt: skip
    events.to_parquet(tmp_path / "clean_events.parquet")
    attach_to_events(
        events, make_versions(), assemble_transcripts(make_components())
    ).to_parquet(tmp_path / OUTPUT_FILE.name, index=False)
    monkeypatch.setattr(predict_llm, "DATA_DIR", tmp_path)
    loaded = predict_llm.load_events_with_text("2025Q4")
    assert loaded["event_id"].tolist() == ["a", "b"]  # "c" has no transcript
    assert loaded["text"].str.startswith("Presentation").all()


@pytest.mark.wrds
def test_pulled_text_covers_the_events():
    """Almost every cleaned event has a usable transcript, one row each."""
    if not (OUTPUT_FILE.exists() and EVENTS_FILE.exists()):
        pytest.skip("ciq_transcripts.parquet or clean_events.parquet not built yet")
    text = load_transcript_text()
    events = pd.read_parquet(EVENTS_FILE, columns=["event_id"])
    assert not text["event_id"].duplicated().any()
    assert text["event_id"].isin(events["event_id"]).all()
    assert len(text) >= 0.95 * len(events)
    assert (text["text"].str.split().str.len() >= 200).mean() >= 0.95
