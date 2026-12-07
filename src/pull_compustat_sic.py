"""Pull Compustat SIC codes and assign each firm its Fama-French 12 industry.

The industry is used for Table 1 Panel A (events by reporting week and industry). The
SIC code is the Compustat header code (comp.company.sic), that is, the firm's current
industry rather than the one on the event date, which is fine for a one-quarter window.
The mapping follows Ken French's 12-industry definitions (Siccodes12). The paper labels
the money industry "Fin", so the labels follow paper_values.FF12_INDUSTRIES. Cached as
parquet under DATA_DIR and never committed.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from settings import config

DATA_DIR = Path(config("DATA_DIR"))
OUTPUT_FILE = DATA_DIR / "compustat_sic.parquet"

# Ken French's 12-industry SIC ranges (inclusive). A code in no range is "Other".
FF12_RANGES = {
    "NoDur": [(100, 999), (2000, 2399), (2700, 2749), (2770, 2799), (3100, 3199),
              (3940, 3989)],
    "Durbl": [(2500, 2519), (2590, 2599), (3630, 3659), (3710, 3711), (3714, 3714),
              (3716, 3716), (3750, 3751), (3792, 3792), (3900, 3939), (3990, 3999)],
    "Manuf": [(2520, 2589), (2600, 2699), (2750, 2769), (3000, 3099), (3200, 3569),
              (3580, 3629), (3700, 3709), (3712, 3713), (3715, 3715), (3717, 3749),
              (3752, 3791), (3793, 3799), (3830, 3839), (3860, 3899)],
    "Enrgy": [(1200, 1399), (2900, 2999)],
    "Chems": [(2800, 2829), (2840, 2899)],
    "BusEq": [(3570, 3579), (3660, 3692), (3694, 3699), (3810, 3829), (7370, 7379)],
    "Telcm": [(4800, 4899)],
    "Utils": [(4900, 4949)],
    "Shops": [(5000, 5999), (7200, 7299), (7600, 7699)],
    "Hlth": [(2830, 2839), (3693, 3693), (3840, 3859), (8000, 8099)],
    "Fin": [(6000, 6999)],
}  # fmt: skip


def sic_to_ff12(sic):
    """Map SIC codes to Fama-French 12 labels; a missing or unparsable code stays NaN."""
    codes = pd.to_numeric(pd.Series(sic), errors="coerce")
    labels = pd.Series(np.where(codes.notna(), "Other", None), index=codes.index)
    for industry, ranges in FF12_RANGES.items():
        for low, high in ranges:
            labels[codes.between(low, high)] = industry
    return labels.where(codes.notna())


def pull_compustat_sic(wrds_username=None):
    """Return one row per gvkey with its Compustat header SIC code and company name."""
    import wrds

    db = wrds.Connection(wrds_username=wrds_username or config("WRDS_USERNAME"))
    try:
        df = db.raw_sql("SELECT gvkey, conm, sic FROM comp.company")
    finally:
        db.close()
    df["sic"] = pd.to_numeric(df["sic"], errors="coerce").astype("Int64")
    return df.drop_duplicates("gvkey").reset_index(drop=True)


def load_ff12(data_dir=DATA_DIR):
    """Load the cached SIC table with its Fama-French 12 industry: gvkey, sic, ff12."""
    df = pd.read_parquet(Path(data_dir) / OUTPUT_FILE.name)
    return df.assign(ff12=sic_to_ff12(df["sic"]).to_numpy())[["gvkey", "sic", "ff12"]]


if __name__ == "__main__":
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    table = pull_compustat_sic()
    table.to_parquet(OUTPUT_FILE)
    counts = sic_to_ff12(table["sic"]).value_counts(dropna=False)
    print(f"Wrote {len(table):,} firms to {OUTPUT_FILE}\n{counts.to_string()}")
