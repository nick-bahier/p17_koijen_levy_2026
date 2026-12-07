"""Pull quarterly EPS from Compustat (comp.fundq) to reconcile the I/B/E/S actuals.

I/B/E/S reports "street" EPS and Compustat reports GAAP EPS, so they differ legitimately for
some firms. The comparison (validation.py) is there to catch gross errors such as units or
split adjustment. Cached as parquet under DATA_DIR and never committed.
"""

from pathlib import Path

import pandas as pd
import wrds

from settings import END_DATE, START_DATE, config

DATA_DIR = Path(config("DATA_DIR"))
OUTPUT_FILE = DATA_DIR / "compustat_eps.parquet"
FISCAL_LOOKBACK_DAYS = (
    200  # an announcement in START_DATE reports a quarter that ended earlier
)


def pull_compustat_eps(wrds_username=None, start=START_DATE, end=END_DATE):
    """Return basic and diluted quarterly EPS (excluding extraordinary items) per firm-quarter.

    Standard Compustat filters: industrial format, standardized data, domestic population
    source, consolidated statements. `datadate` is the fiscal quarter end, which matches the
    I/B/E/S forecast period end (`fpedats`).
    """
    first = start - pd.Timedelta(days=FISCAL_LOOKBACK_DAYS)
    query = f"""
        SELECT gvkey, datadate, rdq, epspxq, epsfxq
        FROM comp.fundq
        WHERE indfmt = 'INDL' AND datafmt = 'STD' AND popsrc = 'D' AND consol = 'C'
          AND datadate BETWEEN '{first:%Y-%m-%d}' AND '{end:%Y-%m-%d}'
    """
    db = wrds.Connection(wrds_username=wrds_username or config("WRDS_USERNAME"))
    try:
        df = db.raw_sql(query)
    finally:
        db.close()
    for col in ["datadate", "rdq"]:
        df[col] = pd.to_datetime(df[col])
    return df.sort_values(["gvkey", "datadate"]).reset_index(drop=True)


def load_compustat_eps(data_dir=DATA_DIR):
    """Load the cached Compustat EPS written by `pull_compustat_eps`."""
    return pd.read_parquet(Path(data_dir) / OUTPUT_FILE.name)


if __name__ == "__main__":
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    eps = pull_compustat_eps()
    eps.to_parquet(OUTPUT_FILE)
    print(f"Wrote {len(eps):,} firm-quarters to {OUTPUT_FILE}")
