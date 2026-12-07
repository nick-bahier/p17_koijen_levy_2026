"""Pull Capital IQ earnings-call metadata from WRDS (ciq_transcripts).

One row per earnings call and company (`keydevid`, `companyid`; a joint call covers several
companies): when the call happened and the earliest moment any transcript version existed. Transcript text is pulled separately for the prediction
step. The raw pull is cached as parquet under DATA_DIR and never committed. WRDS
credentials come from WRDS_USERNAME in .env.
"""

from pathlib import Path

import pandas as pd
import wrds
from settings import END_DATE, START_DATE, config

DATA_DIR = Path(config("DATA_DIR"))
OUTPUT_FILE = DATA_DIR / "ciq_transcript_events.parquet"
EVENT_TYPE = "Earnings Calls"  # other event types (conferences, M&A calls) are excluded


def pull_transcript_events(wrds_username=None, start=START_DATE, end=END_DATE):
    """Return one row per earnings call between `start` and `end`.

    A call has several transcript versions (spellchecked, edited, proofed, ...), so the
    earliest creation time across versions is when a transcript first became usable.
    Both timestamps are returned as timezone-aware UTC.
    """
    query = f"""
        SELECT keydevid::bigint AS keydevid,
               companyid::bigint AS companyid,
               companyname,
               MIN(mostimportantdateutc + mostimportanttimeutc) AS call_utc,
               MIN(transcriptcreationdate_utc + transcriptcreationtime_utc)
                   AS transcript_available_utc,
               COUNT(DISTINCT transcriptid) AS n_transcript_versions
        FROM ciq_transcripts.wrds_transcript_detail
        WHERE keydeveventtypename = '{EVENT_TYPE}'
          AND mostimportantdateutc BETWEEN '{start:%Y-%m-%d}' AND '{end:%Y-%m-%d}'
        GROUP BY keydevid, companyid, companyname
    """
    db = wrds.Connection(wrds_username=wrds_username or config("WRDS_USERNAME"))
    try:
        df = db.raw_sql(query, date_cols=["call_utc", "transcript_available_utc"])
    finally:
        db.close()
    for col in ["call_utc", "transcript_available_utc"]:
        df[col] = pd.to_datetime(df[col]).dt.tz_localize("UTC")
    return df.sort_values("call_utc").reset_index(drop=True)


def load_transcript_events(data_dir=DATA_DIR):
    """Load the cached earnings-call metadata written by `pull_transcript_events`."""
    return pd.read_parquet(Path(data_dir) / OUTPUT_FILE.name)


if __name__ == "__main__":
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    events = pull_transcript_events()
    events.to_parquet(OUTPUT_FILE)
    print(f"Wrote {len(events):,} earnings calls to {OUTPUT_FILE}")
