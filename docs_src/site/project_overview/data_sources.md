# Data Sources

## Overview

The replication needs analyst expectations, earnings-call transcripts and stock returns for
every US earnings announcement. All sources are reached through WRDS with a university
account; none of the raw or derived data is committed to the repository.

## Datasets

| Dataset | Source | Frequency | Description |
|---------|--------|-----------|-------------|
| Earnings-call transcripts | Capital IQ via WRDS (`ciq_transcripts`) | Event | Call time and the time each transcript version was created. Runs through 2026-11-14. |
| Analyst consensus and actual EPS | I/B/E/S via WRDS (`tr_ibes`) | Monthly snapshots | Next-quarter EPS consensus, coverage and dispersion, with the actual and its announcement date. Ends 2026-08-20. |
| Transcript text | Capital IQ via WRDS (`ciqtranscriptcomponent`) | Event | The earliest transcript version of each cleaned call, one row per component (prepared remark, question, answer), with the lookup tables that name the component types. |
| Identifier links | WRDS (`wrdsapps.ibcrsphist`, `ciq_common.wrds_gvkey`, `crsp.ccmxpf_linktable`) | Static, dated | Join I/B/E/S, Capital IQ and CRSP. |
| Quarterly EPS | Compustat via WRDS (`comp.fundq`) | Quarterly | Independent check on the I/B/E/S actuals. |
| Prices and returns | CRSP via WRDS, and a free daily price API for 2026 | Daily | Pre-announcement price and returns (Part 1's pulls). |

## Data Pipeline

- Each source has one `pull_*.py` file that saves the raw table under `_data/`.
- `clean_events.py` links the sources and builds one row per announcement, with each
  filter's counts saved as a funnel table.
- The update season is July to August 2026 because I/B/E/S on WRDS ends on 2026-08-20, so
  October to December 2026 has no analyst consensus.
- Transcripts reach WRDS about three weeks late, so every 2026 result is computed after
  the fact and not in real time.
- `pull_transcript_text.py` runs after `clean_events.py` and pulls the earliest transcript version of each cleaned call; Parts 3 and 4 read it with `load_transcript_text()` and `assemble_transcripts()`.
