"""Checks on the cached Capital IQ earnings-call metadata (needs the WRDS pull)."""

import pytest
from pull_ciq_transcripts import OUTPUT_FILE, load_transcript_events
from tolerances import LAG_MAX_NEGATIVE_SHARE


@pytest.fixture(scope="module")
def events():
    """The cached pull; skips until `doit pull_ciq_transcripts` has run."""
    if not OUTPUT_FILE.exists():
        pytest.skip("ciq_transcript_events.parquet not pulled yet")
    return load_transcript_events()


@pytest.mark.wrds
def test_one_row_per_call_and_company(events):
    """The pull has one row per call and company; a joint call covers several companies."""
    assert not events.duplicated(["keydevid", "companyid"]).any()


@pytest.mark.wrds
def test_transcripts_not_created_before_calls(events):
    """Almost no transcript should be created before its call; more means bad timestamps."""
    negative = (events["transcript_available_utc"] < events["call_utc"]).mean()
    assert negative <= LAG_MAX_NEGATIVE_SHARE
