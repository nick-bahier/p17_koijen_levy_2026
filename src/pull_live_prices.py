"""Pull daily prices for the live 2026 season from a free price API, since CRSP lags.

CRSP on WRDS is released with a delay, so it may not cover the 2026Q3 update season yet.
This pull downloads Yahoo Finance daily bars (yfinance) for every firm with an I/B/E/S
announcement in the update window, plus the market proxy, and stores them in CRSP's shape
(permno, date, openprc, prc, ret). `load_crsp_daily` uses them only on security-days CRSP
lacks, and the `wrds` tests compare the two sources wherever both exist. The pull
starts a month before the end of the replication season, which CRSP covers, so that
comparison always has shared days.

Definitions, so the legs match CRSP's:
    prc, openprc  Yahoo close and open, adjusted for splits but not for dividends
    ret           change in Yahoo's adjusted close (splits and dividends), like CRSP ret

Cached as parquet under DATA_DIR and never committed. Firms are found through I/B/E/S
(official ticker) and the I/B/E/S to CRSP link, using the same link rule as clean_events.
"""

from pathlib import Path

import pandas as pd

from settings import (
    MARKET_PROXY_TICKER,
    REPLICATION_END,
    UPDATE_END,
    UPDATE_START,
    config,
)

DATA_DIR = Path(config("DATA_DIR"))
STOCK_FILE = DATA_DIR / "live_prices.parquet"
MARKET_FILE = DATA_DIR / "live_vti_daily.parquet"
# Start a month before the replication season ends, so CRSP and Yahoo share days to
# compare; end late enough for the five-day drift after the last update event.
PULL_START = pd.Timestamp(REPLICATION_END) - pd.Timedelta(days=30)
PULL_END = pd.Timestamp(UPDATE_END) + pd.Timedelta(days=21)
BATCH = 200


def yahoo_symbol(ticker):
    """Yahoo writes share classes with a dash (BRK-B) where I/B/E/S uses a dot (BRK.B)."""
    return str(ticker).strip().upper().replace(".", "-").replace("/", "-")


def update_universe():
    """One row per permno announcing in the update window, with the ticker to download."""
    from clean_events import add_permno_from_ibes, select_consensus
    from pull_ibes import load_ibes_quarterly
    from pull_links import load_link_table

    events = select_consensus(load_ibes_quarterly())
    events = events[events["anndats_act"].between(UPDATE_START, UPDATE_END)]
    events = add_permno_from_ibes(events, load_link_table("ibes_crsp_link"))
    events = events.dropna(subset=["permno", "oftic"]).sort_values("anndats_act")
    latest = events.drop_duplicates("permno", keep="last")
    return pd.DataFrame(
        {
            "permno": latest["permno"].astype("int64").to_numpy(),
            "symbol": latest["oftic"].map(yahoo_symbol).to_numpy(),
        }
    )


def bars_to_long(bars):
    """Turn yfinance's wide download (field, symbol) into one row per symbol and day."""
    frames = []
    fields = {"Open": "openprc", "Close": "prc", "Adj Close": "adj_close"}
    if not isinstance(bars.columns, pd.MultiIndex):
        return pd.DataFrame(columns=["date", *fields.values(), "symbol"])
    symbols = bars.columns.get_level_values(1).unique()
    for symbol in symbols:
        one = pd.DataFrame(
            {
                new: bars[(old, symbol)]
                for old, new in fields.items()
                if (old, symbol) in bars
            }
        )
        frames.append(one.dropna(how="all").assign(symbol=symbol))
    if not frames:
        return pd.DataFrame(columns=["date", *fields.values(), "symbol"])
    long = pd.concat(frames).rename_axis("date").reset_index()
    long["date"] = pd.to_datetime(long["date"]).dt.tz_localize(None).dt.normalize()
    return long


def to_crsp_shape(long, universe):
    """Attach permno, compute the total return from the adjusted close, keep CRSP's columns."""
    long = long.merge(universe, on="symbol", how="inner").sort_values(
        ["permno", "date"]
    )
    long["ret"] = long.groupby("permno")["adj_close"].pct_change(fill_method=None)
    cols = ["permno", "date", "openprc", "prc", "ret", "symbol"]
    return long[cols].reset_index(drop=True)


def download(symbols, start=PULL_START, end=PULL_END):
    """Download daily bars in batches; a symbol Yahoo does not know is simply absent."""
    import yfinance as yf

    pieces = []
    for i in range(0, len(symbols), BATCH):
        bars = yf.download(
            symbols[i : i + BATCH],
            start=f"{start:%Y-%m-%d}",
            end=f"{end + pd.Timedelta(days=1):%Y-%m-%d}",
            auto_adjust=False,
            actions=False,
            group_by="column",
            threads=True,
            progress=False,
        )
        if not bars.empty:
            if not isinstance(bars.columns, pd.MultiIndex):
                bars.columns = pd.MultiIndex.from_product(
                    [bars.columns, symbols[i : i + 1]]
                )
            pieces.append(bars_to_long(bars))
    return (
        pd.concat(pieces, ignore_index=True) if pieces else bars_to_long(pd.DataFrame())
    )


def pull_live_prices():
    """Return (stock rows, market rows) for the update season in CRSP's shape."""
    universe = update_universe()
    stocks = to_crsp_shape(download(sorted(universe["symbol"].unique())), universe)
    proxy = pd.DataFrame({"permno": [0], "symbol": [MARKET_PROXY_TICKER]})
    market = to_crsp_shape(download([MARKET_PROXY_TICKER]), proxy)
    return stocks, market, universe


def load_live_prices(data_dir=DATA_DIR):
    """Load the cached live rows as (stocks, market); (None, None) when never pulled."""
    stock_path = Path(data_dir) / STOCK_FILE.name
    market_path = Path(data_dir) / MARKET_FILE.name
    if not (stock_path.exists() and market_path.exists()):
        return None, None
    return pd.read_parquet(stock_path), pd.read_parquet(market_path)


if __name__ == "__main__":
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    stock_rows, market_rows, firms = pull_live_prices()
    stock_rows.to_parquet(STOCK_FILE)
    market_rows.to_parquet(MARKET_FILE)
    found = stock_rows["permno"].nunique()
    print(
        f"Wrote {len(stock_rows):,} stock-days for {found:,} of {len(firms):,} firms "
        f"and {len(market_rows):,} {MARKET_PROXY_TICKER} days"
    )
