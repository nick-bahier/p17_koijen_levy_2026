"""Pull the identifier link tables from WRDS that join I/B/E/S, Capital IQ and CRSP.

Events are keyed on CRSP `permno`: I/B/E/S ticker -> permno via ibcrsphist, and Capital
IQ companyid -> gvkey -> permno via the CIQ gvkey table and the CRSP/Compustat link.
Raw tables are saved whole; clean_events.py chooses the valid link at each event date.
"""

from pathlib import Path

import pandas as pd
import wrds
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
LINK_QUERIES = {
    "ibes_crsp_link": "SELECT * FROM wrdsapps.ibcrsphist",
    "ciq_gvkey": "SELECT * FROM ciq_common.wrds_gvkey",
    "ccm_link": "SELECT * FROM crsp.ccmxpf_linktable",
}


def link_path(name, data_dir=DATA_DIR):
    """Path of the cached parquet for link table `name`."""
    return Path(data_dir) / f"link_{name}.parquet"


def pull_link_tables(wrds_username=None):
    """Return a dict of raw link tables, keyed by the names in LINK_QUERIES."""
    db = wrds.Connection(wrds_username=wrds_username or config("WRDS_USERNAME"))
    try:
        return {name: db.raw_sql(sql) for name, sql in LINK_QUERIES.items()}
    finally:
        db.close()


def load_link_table(name, data_dir=DATA_DIR):
    """Load one cached link table written by `pull_link_tables`."""
    return pd.read_parquet(link_path(name, data_dir))


if __name__ == "__main__":
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for table_name, table in pull_link_tables().items():
        table.to_parquet(link_path(table_name))
        print(f"{table_name}: {len(table):,} rows, columns {list(table.columns)}")
