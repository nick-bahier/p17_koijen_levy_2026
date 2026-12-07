"""Pull CRSP daily stock data (open, close, returns) and the VTI market proxy from WRDS.

CRSP's legacy SIZ files stopped updating after 2024, so the pull reads the CIZ daily file
(crsp.dsf_v2) and renames its columns to the familiar SIZ names (date, openprc, prc, ret,
retx, cfacpr).

Two files are cached under DATA_DIR and never committed:
    crsp_daily.parquet      every security, START_DATE to END_DATE
    crsp_vti_daily.parquet  the market proxy (settings.MARKET_PROXY_TICKER)

`load_crsp_daily` and `load_market_daily` return CRSP rows, filled with the free live
source (pull_live_prices.py) on days CRSP does not cover yet; the `source` column says
which source each row came from.
"""

from pathlib import Path

import pandas as pd

from settings import END_DATE, MARKET_PROXY_TICKER, START_DATE, config

DATA_DIR = Path(config("DATA_DIR"))
STOCK_FILE = DATA_DIR / "crsp_daily.parquet"
MARKET_FILE = DATA_DIR / "crsp_vti_daily.parquet"

COLUMNS = """
    permno, dlycaldt AS date, dlyopen AS openprc, dlyprc AS prc, dlyret AS ret,
    dlyretx AS retx, dlycumfacpr AS cfacpr
"""


def tidy(df):
    """Parse dates and numbers and sort by security and day."""
    df["date"] = pd.to_datetime(df["date"])
    df["permno"] = df["permno"].astype("int64")
    for col in ["openprc", "prc", "ret", "retx", "cfacpr"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df.sort_values(["permno", "date"]).reset_index(drop=True)


def pull_crsp_daily(wrds_username=None, start=START_DATE, end=END_DATE):
    """Return CRSP daily rows for every security and for the market proxy over [start, end]."""
    import wrds

    db = wrds.Connection(wrds_username=wrds_username or config("WRDS_USERNAME"))
    try:
        window = f"dlycaldt BETWEEN '{start:%Y-%m-%d}' AND '{end:%Y-%m-%d}'"
        stocks = db.raw_sql(f"SELECT {COLUMNS} FROM crsp.dsf_v2 WHERE {window}")
        # The proxy's permno never changes, so the legacy name history is enough to find it.
        names = db.raw_sql(
            "SELECT permno, nameenddt FROM crsp.stocknames "
            f"WHERE ticker = '{MARKET_PROXY_TICKER}' ORDER BY nameenddt DESC"
        )
        if names.empty:
            raise LookupError(f"No CRSP permno for {MARKET_PROXY_TICKER}")
        proxy = int(names["permno"].iloc[0])
        market = db.raw_sql(
            f"SELECT {COLUMNS} FROM crsp.dsf_v2 WHERE permno = {proxy} AND {window}"
        )
    finally:
        db.close()
    return tidy(stocks), tidy(market)


def fill_with_live(crsp, live):
    """Append live rows for security-days CRSP lacks, labelling each row's source."""
    crsp = crsp.assign(source="crsp")
    if live is None or live.empty:
        return crsp
    keys = ["permno", "date"]
    have = pd.MultiIndex.from_frame(crsp[keys])
    extra = live[~pd.MultiIndex.from_frame(live[keys]).isin(have)]
    combined = pd.concat([crsp, extra.assign(source="live")], ignore_index=True)
    return combined.sort_values(keys).reset_index(drop=True)


def load_crsp_daily(data_dir=DATA_DIR, live=True):
    """Daily prices with at least permno, date, openprc, prc, ret and source.

    `prc` is CRSP's close (negative when it is a bid/ask midpoint). With `live=True`, the
    cached live prices fill security-days that CRSP has not released yet.
    """
    crsp = pd.read_parquet(Path(data_dir) / STOCK_FILE.name)
    if not live:
        return crsp.assign(source="crsp")
    from pull_live_prices import load_live_prices

    return fill_with_live(crsp, load_live_prices(data_dir)[0])


def load_market_daily(data_dir=DATA_DIR, live=True):
    """Daily rows for the market proxy, in the same shape as `load_crsp_daily`."""
    crsp = pd.read_parquet(Path(data_dir) / MARKET_FILE.name)
    if not live:
        return crsp.assign(source="crsp")
    from pull_live_prices import load_live_prices

    live_market = load_live_prices(data_dir)[1]
    if not crsp.empty and live_market is not None:
        live_market = live_market.assign(permno=int(crsp["permno"].iloc[0]))
    return fill_with_live(crsp, live_market)


if __name__ == "__main__":
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    stock_rows, market_rows = pull_crsp_daily()
    stock_rows.to_parquet(STOCK_FILE)
    market_rows.to_parquet(MARKET_FILE)
    print(
        f"Wrote {len(stock_rows):,} stock-days for {stock_rows['permno'].nunique():,} "
        f"securities, {stock_rows['date'].min():%Y-%m-%d} to "
        f"{stock_rows['date'].max():%Y-%m-%d}, and {len(market_rows):,} "
        f"{MARKET_PROXY_TICKER} days"
    )
