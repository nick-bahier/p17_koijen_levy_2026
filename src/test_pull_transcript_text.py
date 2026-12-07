"""Tests for the transcript-text pull: logic on a stub database, and the data once pulled."""

import re

import pandas as pd
import pytest

import pull_transcript_text as ptt
from clean_events import OUTPUT_FILE as EVENTS_FILE
from tolerances import MIN_SHARE_EVENTS_WITH_TEXT

VERSIONS = pd.DataFrame(
    {
        "keydevid": [1, 1, 2],
        "transcriptid": [11, 10, 20],
        "version": ["Edited Copy", "Spellchecked Copy", "Edited Copy"],
        "created_utc": pd.to_datetime(
            ["2025-10-01 10:00", "2025-10-01 08:00", "2025-10-02 09:00"]
        ),
    }
)
COMPONENTS = pd.DataFrame(
    {
        "transcriptid": [10, 10, 11, 20],
        "transcriptcomponentid": [101, 102, 111, 201],
        "componentorder": [2, 1, 1, 1],
        "transcriptcomponenttypeid": [3, 2, 2, 2],
        "transcriptpersonid": [7, 8, 8, 9],
        "componenttext": ["answer", "question", "edited question", "only remark"],
    }
)


class StubDB:
    """A stand-in for the WRDS connection that answers from canned tables."""

    def __init__(self):
        self.queries = []

    def raw_sql(self, query):
        self.queries.append(query)
        if "ciqtranscriptcomponenttype" in query:
            return pd.DataFrame({"transcriptcomponenttypeid": [2, 3]})
        if "ciqtranscriptspeakertype" in query:
            return pd.DataFrame({"speakertypeid": [1]})
        if "ciqtranscriptcomponent" in query:
            wanted = [
                int(i) for i in re.search(r"IN \(([^)]*)\)", query).group(1).split(",")
            ]
            return COMPONENTS[COMPONENTS["transcriptid"].isin(wanted)]
        wanted = [
            int(i) for i in re.search(r"IN \(([^)]*)\)", query).group(1).split(",")
        ]
        return VERSIONS[VERSIONS["keydevid"].isin(wanted)]


def test_batched_splits_ids_into_chunks():
    """Long id lists are cut into chunks no longer than the batch size."""
    assert list(ptt.batched(range(5), size=2)) == [[0, 1], [2, 3], [4]]


def test_earliest_version_is_chosen_for_each_call():
    """Call 1 has two versions; the one created first (id 10) wins, ties go to the lower id."""
    chosen = ptt.pick_earliest_versions(VERSIONS)
    assert chosen.set_index("keydevid")["transcriptid"].to_dict() == {1: 10, 2: 20}


def test_pull_uses_only_the_earliest_version_and_batches_queries(monkeypatch):
    """Components come only from chosen transcripts, tagged with their call and version."""
    monkeypatch.setattr(ptt, "BATCH_SIZE", 1)
    db = StubDB()
    text, lookups = ptt.pull_transcript_text([1, 2], db=db)
    assert set(text["transcriptid"]) == {10, 20}
    assert set(text["version"]) == {"Spellchecked Copy", "Edited Copy"}
    assert "edited question" not in set(text["componenttext"])
    assert set(lookups) == {"component_types", "speaker_types"}
    component_queries = [q for q in db.queries if "WHERE transcriptid IN" in q]
    assert len(component_queries) == 2  # one query per transcript id with batch size 1


def test_assemble_transcripts_orders_components_and_filters_by_type():
    """Text is joined in reading order, and a type filter keeps only those components."""
    text, _ = ptt.pull_transcript_text([1, 2], db=StubDB())
    full = ptt.assemble_transcripts(text)
    assert full.loc[1] == "question\n\nanswer"
    assert ptt.assemble_transcripts(text, type_ids=[3]).loc[1] == "answer"


@pytest.fixture(scope="module")
def text():
    """The cached transcript components; skips until the pull has run."""
    if not ptt.TEXT_FILE.exists() or not EVENTS_FILE.exists():
        pytest.skip("ciq_transcript_text.parquet not pulled yet")
    return ptt.load_transcript_text()


@pytest.mark.wrds
def test_almost_every_event_has_transcript_text(text):
    """Part 3 reads this text, so nearly every cleaned event must have a transcript."""
    events = pd.read_parquet(EVENTS_FILE, columns=["keydevid"])
    share = events["keydevid"].isin(text["keydevid"]).mean()
    assert share >= MIN_SHARE_EVENTS_WITH_TEXT


@pytest.mark.wrds
def test_components_are_unique_within_a_transcript(text):
    """A component order appears once per transcript, so joined text has no repeats."""
    assert not text.duplicated(["transcriptid", "componentorder"]).any()
