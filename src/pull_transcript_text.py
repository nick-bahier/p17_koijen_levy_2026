"""Pull the earnings-call transcript text for the cleaned events from WRDS (ciq_transcripts).

One row per event in ``clean_events.parquet``. Capital IQ keeps several versions of each
transcript (spellchecked, edited, proofed, audited). We take the **earliest** version of
each call: it is the text that existed closest to the call, and it is the version whose
creation time ``clean_events`` records as ``transcript_available_at_utc``. Later versions
are corrected by editors after the return is known. In practice the earliest version is
a "Spellchecked Copy" for most calls, an "EV Copy" for some, and in 2026 an "AI
Preliminary Copy" for about a fifth of calls; ``transcript_version`` records which.

Output columns (``DATA_DIR/ciq_transcripts.parquet``):

* ``event_id``: key into ``clean_events.parquet``
* ``transcript_id``, ``transcript_version``: the Capital IQ version used
* ``text``: the full call with section headings and speaker labels (what the models read)
* ``prepared``, ``qa``: the spoken text of the presentation and of the Q&A, without
  labels (what the sentiment dictionary scores)

Transcript text is copyrighted. It is cached under DATA_DIR, which is git-ignored, and
must never be committed. WRDS credentials come from WRDS_USERNAME in .env.
"""

from pathlib import Path

import pandas as pd
import wrds

from settings import config

DATA_DIR = Path(config("DATA_DIR"))
EVENTS_FILE = DATA_DIR / "clean_events.parquet"
OUTPUT_FILE = DATA_DIR / "ciq_transcripts.parquet"
EVENT_TYPE = "Earnings Calls"
CHUNK = 250  # ids per query: keeps each result small enough to hold in memory

# ciq_transcripts.ciqtranscriptcomponenttype: 1 operator message, 2 presenter speech and
# 5 section marker belong to the presentation; 3 question, 4 answer, 6 section marker,
# 7 operator message and 8 unknown belong to the Q&A.
PREPARED_TYPES = {1, 2, 5}
PREPARED_HEADING = "Presentation"
QA_HEADING = "Question and Answer"
OUTPUT_COLUMNS = [
    "event_id",
    "transcript_id",
    "transcript_version",
    "text",
    "prepared",
    "qa",
]


# ---------------------------------------------------------------------------
# Pure helpers (unit tested in CI)
# ---------------------------------------------------------------------------
def earliest_version(versions):
    """Keep, for each call and company, the transcript version that was created first."""
    ordered = versions.sort_values(["created_utc", "transcript_id"])
    return ordered.drop_duplicates(["keydevid", "companyid"]).reset_index(drop=True)


def _speech(rows):
    """The spoken text of some components, one paragraph each, without labels."""
    return "\n\n".join(rows["componenttext"])


def _labeled(rows):
    """The same components with each speaker's name and role in front."""
    lines = []
    for name, role, text in zip(rows["speaker"], rows["speaker_type"], rows["componenttext"]):  # fmt: skip
        label = name if isinstance(name, str) and name else None
        if label and isinstance(role, str) and role:
            label = f"{label} ({role})"
        lines.append(f"{label}: {text}" if label else text)
    return "\n\n".join(lines)


def assemble_transcripts(components):
    """Turn component rows into one row per transcript: ``text``, ``prepared`` and ``qa``.

    ``components`` has one row per spoken component, with ``transcript_id``,
    ``componentorder``, ``transcriptcomponenttypeid``, ``speaker``, ``speaker_type`` and
    ``componenttext``. Empty components (section markers) are dropped.
    """
    comp = components.drop_duplicates(["transcript_id", "componentorder"]).copy()
    comp["componenttext"] = comp["componenttext"].fillna("").str.strip()
    comp = comp[comp["componenttext"] != ""].sort_values(
        ["transcript_id", "componentorder"]
    )
    is_prepared = comp["transcriptcomponenttypeid"].isin(PREPARED_TYPES)
    rows = []
    for transcript_id, call in comp.groupby("transcript_id", sort=True):
        prepared, qa = call[is_prepared[call.index]], call[~is_prepared[call.index]]
        parts = []
        if len(prepared):
            parts.append(f"{PREPARED_HEADING}\n\n{_labeled(prepared)}")
        if len(qa):
            parts.append(f"{QA_HEADING}\n\n{_labeled(qa)}")
        rows.append(
            {
                "transcript_id": transcript_id,
                "text": "\n\n".join(parts),
                "prepared": _speech(prepared),
                "qa": _speech(qa),
            }
        )
    return pd.DataFrame(rows, columns=["transcript_id", "text", "prepared", "qa"])


def attach_to_events(events, versions, transcripts):
    """One row per event that has a transcript, keyed by ``event_id``."""
    chosen = earliest_version(versions)
    out = events[["event_id", "keydevid", "companyid"]].merge(
        chosen[["keydevid", "companyid", "transcript_id", "transcript_version"]],
        on=["keydevid", "companyid"],
        how="inner",
        validate="one_to_one",
    )
    out = out.merge(transcripts, on="transcript_id", how="inner")
    return out[OUTPUT_COLUMNS].reset_index(drop=True)


# ---------------------------------------------------------------------------
# WRDS queries
# ---------------------------------------------------------------------------
def _chunks(ids, size=CHUNK):
    ids = sorted({int(i) for i in ids})
    return [ids[i : i + size] for i in range(0, len(ids), size)]


def _id_list(ids):
    return ", ".join(str(int(i)) for i in ids)


def pull_versions(db, keydevids):
    """Every transcript version of the given calls, with its creation time."""
    frames = []
    for ids in _chunks(keydevids, 2000):
        frames.append(
            db.raw_sql(
                f"""
                SELECT keydevid::bigint AS keydevid,
                       companyid::bigint AS companyid,
                       transcriptid::bigint AS transcript_id,
                       transcriptcollectiontypename AS transcript_version,
                       transcriptcreationdate_utc + transcriptcreationtime_utc
                           AS created_utc
                FROM ciq_transcripts.wrds_transcript_detail
                WHERE keydeveventtypename = '{EVENT_TYPE}'
                  AND keydevid IN ({_id_list(ids)})
                """,
                date_cols=["created_utc"],
            )
        )
    return pd.concat(frames, ignore_index=True)


def pull_components(db, transcript_ids):
    """The spoken components of the given transcripts, with speaker names and roles."""
    frames = []
    chunks = _chunks(transcript_ids)
    for i, ids in enumerate(chunks, 1):
        frames.append(
            db.raw_sql(
                f"""
                SELECT c.transcriptid::bigint AS transcript_id,
                       c.componentorder,
                       c.transcriptcomponenttypeid,
                       p.transcriptpersonname AS speaker,
                       p.speakertypename AS speaker_type,
                       c.componenttext
                FROM ciq_transcripts.ciqtranscriptcomponent AS c
                LEFT JOIN ciq_transcripts.wrds_transcript_person AS p
                       ON p.transcriptcomponentid = c.transcriptcomponentid
                WHERE c.transcriptid IN ({_id_list(ids)})
                """
            )
        )
        print(f"  transcripts pulled: {min(i * CHUNK, len(transcript_ids)):,}")
    return pd.concat(frames, ignore_index=True)


def pull_transcript_text(events, wrds_username=None):
    """Return the transcript text for each event (see the module docstring)."""
    db = wrds.Connection(wrds_username=wrds_username or config("WRDS_USERNAME"))
    try:
        versions = pull_versions(db, events["keydevid"])
        wanted = earliest_version(
            versions.merge(events[["keydevid", "companyid"]].drop_duplicates())
        )
        components = pull_components(db, wanted["transcript_id"].unique())
    finally:
        db.close()
    return attach_to_events(events, versions, assemble_transcripts(components))


def load_transcript_text(data_dir=DATA_DIR, columns=None):
    """Load the cached transcript text written by `pull_transcript_text`."""
    return pd.read_parquet(Path(data_dir) / OUTPUT_FILE.name, columns=columns)


if __name__ == "__main__":
    clean_events = pd.read_parquet(
        EVENTS_FILE, columns=["event_id", "keydevid", "companyid"]
    )
    transcripts = pull_transcript_text(clean_events)
    transcripts.to_parquet(OUTPUT_FILE, index=False)
    print(
        f"Wrote transcript text for {len(transcripts):,} of {len(clean_events):,} "
        f"events to {OUTPUT_FILE}"
    )
