# Data Sources

## Overview

The replication needs analyst expectations, earnings-call transcripts and stock returns for
every US earnings announcement. All sources are reached through WRDS with a university
account, apart from 2026 prices from Yahoo Finance and the dictionary. None of the raw data is
committed to the repository, only the frozen prediction logs.

## Datasets

| Dataset | Source | Frequency | Description |
|---------|--------|-----------|-------------|
| Earnings-call transcripts | Capital IQ via WRDS (`ciq_transcripts`) | Event | Call time and the time each transcript version was created. Runs through 2026-11-14. |
| Analyst consensus and actual EPS | I/B/E/S via WRDS (`tr_ibes`) | Monthly snapshots | Next-quarter EPS consensus, coverage and dispersion, with the actual and its announcement date. Ends 2026-08-20. |
| Identifier links | WRDS (`wrdsapps.ibcrsphist`, `ciq_common.wrds_gvkey`, `crsp.ccmxpf_linktable`) | Static, dated | Join I/B/E/S, Capital IQ and CRSP. |
| Quarterly EPS | Compustat via WRDS (`comp.fundq`) | Quarterly | Independent check on the I/B/E/S actuals. |
| Prices and returns | CRSP via WRDS (`crsp.dsf_v2`) | Daily | Open and close prices, total returns and the VTI market proxy. Ends 2025-12-31. |
| 2026 prices | Yahoo Finance (`yfinance`) | Daily | Prices for the 2026Q3 update, since CRSP ends in December 2025. Checked against CRSP where the two overlap. |
| Industry codes | Compustat via WRDS (`comp.company`) | Static | SIC codes, mapped to the Fama-French 12 industries. |
| Transcript text | Capital IQ via WRDS (`ciq_transcripts`) | Event | Text of the full call, the prepared remarks and the Q&A, cached locally and never committed. |
| Sentiment dictionary | Loughran-McDonald master dictionary (1993-2025) | Static | Positive and negative word lists for the tone baseline. |
| Model predictions | Frozen logs in `data_manual/predictions/` | Event | One prediction per event and system, with model, prompt and timestamps. Committed, so no API key is needed to rebuild the tables. |

## Data Pipeline

- Each source has one `pull_*.py` file that saves the raw table under `_data/`.
- `clean_events.py` links the sources and builds one row per announcement, with each
  filter's counts saved as a funnel table.
- The update season is July to August 2026 because I/B/E/S on WRDS ends on 2026-08-20, so
  October to December 2026 has no analyst consensus.
- Transcripts reach WRDS about three weeks late, so every 2026 result is computed after
  the fact and not in real time.
