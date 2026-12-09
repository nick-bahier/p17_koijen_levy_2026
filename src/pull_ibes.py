"""Pull quarterly I/B/E/S EPS consensus snapshots and actuals from WRDS (tr_ibes).

Each row is one monthly consensus snapshot (`statpers`) for one firm-quarter, with the
actual EPS and its announcement date/time attached by I/B/E/S. The raw pull keeps all
snapshots; choosing the last one strictly before the announcement is a cleaning step
(clean_events.py). Cached as parquet under DATA_DIR and never committed.
"""

from pathlib import Path

import pandas as pd
import wrds
from settings import END_DATE, START_DATE, config

DATA_DIR = Path(config("DATA_DIR"))
OUTPUT_FILE = DATA_DIR / "ibes_statsum_quarterly.parquet"


def pull_ibes_quarterly(wrds_username=None, start=START_DATE, end=END_DATE):
    """Return consensus snapshots for US firms' next-quarter EPS announced in [start, end].

    Filters: EPS measure, quarterly periodicity, fpi = 6 (the quarter about to be
    reported), US firms, USD. `numest` is the analyst coverage and `stdev` the dispersion.
    """
    query = f"""
        SELECT ticker, cusip, oftic, cname, statpers, fpedats, numest, meanest,
               medest, stdev, actual, curr_act, anndats_act, anntims_act
        FROM tr_ibes.statsum_epsus
        WHERE measure = 'EPS' AND fiscalp = 'QTR' AND fpi = '6'
          AND usfirm = 1 AND curcode = 'USD'
          AND anndats_act BETWEEN '{start:%Y-%m-%d}' AND '{end:%Y-%m-%d}'
    """
    db = wrds.Connection(wrds_username=wrds_username or config("WRDS_USERNAME"))
    try:
        df = db.raw_sql(query)
    finally:
        db.close()
    for col in ["statpers", "fpedats", "anndats_act"]:
        df[col] = pd.to_datetime(df[col])
    return df.sort_values(["ticker", "fpedats", "statpers"]).reset_index(drop=True)


def load_ibes_quarterly(data_dir=DATA_DIR):
    """Load the cached I/B/E/S snapshots written by `pull_ibes_quarterly`."""
    return pd.read_parquet(Path(data_dir) / OUTPUT_FILE.name)


if __name__ == "__main__":
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    snapshots = pull_ibes_quarterly()
    snapshots.to_parquet(OUTPUT_FILE)
    print(f"Wrote {len(snapshots):,} snapshots to {OUTPUT_FILE}")
