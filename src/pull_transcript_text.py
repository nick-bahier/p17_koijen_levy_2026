"""Pull earnings-call transcript text from Capital IQ (ciq_transcripts) for the cleaned events.

Each call has several transcript versions (spellchecked, edited, proofed, ...). We use the
earliest created version of each call: it is what a real-time system could have read first,
which is the setting the paper's benchmark tests. The raw pull keeps one row per transcript
component (a prepared remark, a question, an answer, ...) with its type id, and the two
small lookup tables that name the component and speaker types, so Part 4 can separate
prepared remarks from the Q&A. Licensed text: cached under DATA_DIR and never committed.
"""

from pathlib import Path

import pandas as pd
import wrds

from clean_events import OUTPUT_FILE as EVENTS_FILE
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
TEXT_FILE = DATA_DIR / "ciq_transcript_text.parquet"
COMPONENT_TYPES_FILE = DATA_DIR / "ciq_component_types.parquet"
SPEAKER_TYPES_FILE = DATA_DIR / "ciq_speaker_types.parquet"
BATCH_SIZE = 500  # ids per SQL query, to keep each query small


def batched(items, size=None):
    """Yield consecutive lists of at most `size` items (default BATCH_SIZE)."""
    size = size or BATCH_SIZE
    items = list(items)
    for start in range(0, len(items), size):
        yield items[start : start + size]


def _id_list(ids):
    """Format integer ids for an SQL IN clause."""
    return ", ".join(str(int(i)) for i in ids)


def fetch_versions(keydevids, db):
    """Return every transcript version (one row per call and version) for the given calls."""
    frames = []
    for chunk in batched(keydevids):
        query = f"""
            SELECT keydevid::bigint AS keydevid,
                   transcriptid::bigint AS transcriptid,
                   transcriptcollectiontypename AS version,
                   (transcriptcreationdate_utc + transcriptcreationtime_utc) AS created_utc
            FROM ciq_transcripts.wrds_transcript_detail
            WHERE keydevid IN ({_id_list(chunk)})
        """
        frames.append(db.raw_sql(query))
    return pd.concat(frames, ignore_index=True)


def pick_earliest_versions(versions):
    """Keep, for each call, the transcript version that was created first (ties: lowest id)."""
    ordered = versions.sort_values(["keydevid", "created_utc", "transcriptid"])
    return ordered.drop_duplicates("keydevid").reset_index(drop=True)


def pull_components(transcript_ids, db):
    """Return the text components of the given transcripts, in reading order."""
    frames = []
    for chunk in batched(transcript_ids):
        query = f"""
            SELECT transcriptid::bigint AS transcriptid,
                   transcriptcomponentid::bigint AS transcriptcomponentid,
                   componentorder, transcriptcomponenttypeid, transcriptpersonid,
                   componenttext
            FROM ciq_transcripts.ciqtranscriptcomponent
            WHERE transcriptid IN ({_id_list(chunk)})
            ORDER BY transcriptid, componentorder
        """
        frames.append(db.raw_sql(query))
    return pd.concat(frames, ignore_index=True)


def pull_lookup_tables(db):
    """Return the whole component-type and speaker-type lookup tables."""
    return {
        "component_types": db.raw_sql(
            "SELECT * FROM ciq_transcripts.ciqtranscriptcomponenttype"
        ),
        "speaker_types": db.raw_sql(
            "SELECT * FROM ciq_transcripts.ciqtranscriptspeakertype"
        ),
    }


def pull_transcript_text(keydevids, wrds_username=None, db=None):
    """Return (components, lookups) for the earliest transcript version of each call.

    `components` has one row per transcript component with its `keydevid`, the chosen
    transcript's `version` name and creation time. Pass a stub as `db` to test without WRDS.
    """
    own_connection = db is None
    if own_connection:
        db = wrds.Connection(wrds_username=wrds_username or config("WRDS_USERNAME"))
    try:
        versions = pick_earliest_versions(fetch_versions(keydevids, db))
        components = pull_components(versions["transcriptid"], db)
        lookups = pull_lookup_tables(db)
    finally:
        if own_connection:
            db.close()
    chosen = versions[["keydevid", "transcriptid", "version", "created_utc"]]
    return components.merge(chosen, on="transcriptid", how="inner"), lookups


def assemble_transcripts(components, type_ids=None):
    """Join each call's components, in reading order, into one text per `keydevid`.

    `type_ids` optionally keeps only some `transcriptcomponenttypeid` values, for example
    the prepared-remarks or Q&A types named in the component-type lookup table.
    """
    kept = components
    if type_ids is not None:
        kept = kept[kept["transcriptcomponenttypeid"].isin(type_ids)]
    kept = kept.dropna(subset=["componenttext"]).sort_values(
        ["keydevid", "componentorder"]
    )
    return kept.groupby("keydevid")["componenttext"].agg("\n\n".join)


def load_transcript_text(data_dir=DATA_DIR):
    """Load the cached transcript components written by `pull_transcript_text`."""
    return pd.read_parquet(Path(data_dir) / TEXT_FILE.name)


def load_component_types(data_dir=DATA_DIR):
    """Load the cached component-type lookup table."""
    return pd.read_parquet(Path(data_dir) / COMPONENT_TYPES_FILE.name)


def load_speaker_types(data_dir=DATA_DIR):
    """Load the cached speaker-type lookup table."""
    return pd.read_parquet(Path(data_dir) / SPEAKER_TYPES_FILE.name)


if __name__ == "__main__":
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    events = pd.read_parquet(EVENTS_FILE, columns=["keydevid"])
    call_ids = events["keydevid"].dropna().astype("int64").unique()
    text, lookups = pull_transcript_text(call_ids)
    text.to_parquet(TEXT_FILE)
    lookups["component_types"].to_parquet(COMPONENT_TYPES_FILE)
    lookups["speaker_types"].to_parquet(SPEAKER_TYPES_FILE)
    n_calls = text["keydevid"].nunique()
    print(
        f"Wrote {len(text):,} components for {n_calls:,} of {len(call_ids):,} calls "
        f"to {TEXT_FILE}"
    )
    print(lookups["component_types"].to_string())
