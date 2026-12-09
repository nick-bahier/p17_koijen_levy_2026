# P17 Koijen Levy 2026


```{raw} html
<p class="cb-freshness">Code updated <time class="cb-relative-time" datetime="2026-12-09T08:08:15+00:00" title="2026-12-09 08:08 UTC">2026-12-09</time></p>
```


Last updated: {sub-ref}`today`



```{toctree}
:maxdepth: 1
:caption: Project Notes

project_overview
extension
```



## Table of Contents

```{toctree}
:maxdepth: 1
:caption: Notebooks 📖
01. A Tour of the Cleaned Earnings Events <cb/notebooks/nick-bahier--p17_koijen_levy_2026/01_clean_events_tour>
```



```{toctree}
:maxdepth: 1
:caption: Pipeline Charts 📈
cb/charts.md
```

```{postlist}
:format: "{title}"
```


```{toctree}
:maxdepth: 1
:caption: Pipeline Dataframes 📊
cb/dataframes/nick-bahier--p17_koijen_levy_2026/ciq_transcript_events.md
cb/dataframes/nick-bahier--p17_koijen_levy_2026/clean_events.md
cb/dataframes/nick-bahier--p17_koijen_levy_2026/clean_events_funnel.md
cb/dataframes/nick-bahier--p17_koijen_levy_2026/compustat_eps.md
cb/dataframes/nick-bahier--p17_koijen_levy_2026/compustat_sic.md
cb/dataframes/nick-bahier--p17_koijen_levy_2026/crsp_daily.md
cb/dataframes/nick-bahier--p17_koijen_levy_2026/crsp_vti_daily.md
cb/dataframes/nick-bahier--p17_koijen_levy_2026/extension_r2_by_week.md
cb/dataframes/nick-bahier--p17_koijen_levy_2026/ibes_statsum_quarterly.md
cb/dataframes/nick-bahier--p17_koijen_levy_2026/link_ccm_link.md
cb/dataframes/nick-bahier--p17_koijen_levy_2026/link_ciq_gvkey.md
cb/dataframes/nick-bahier--p17_koijen_levy_2026/link_ibes_crsp_link.md
cb/dataframes/nick-bahier--p17_koijen_levy_2026/live_prices.md
cb/dataframes/nick-bahier--p17_koijen_levy_2026/live_vti_daily.md
cb/dataframes/nick-bahier--p17_koijen_levy_2026/lm_scores.md
```









## Pipeline Specs
| Pipeline Name                   | P17 Koijen Levy 2026                       |
|---------------------------------|--------------------------------------------------------|
| Pipeline ID                     | [nick-bahier/p17_koijen_levy_2026](./index.md)              |
| Maintainer                      | Ujan Banerjee, Apollinaire Abi, Nicolas Bahier, Marco Sukhatme               |
| Contributors                    | Ujan Banerjee, Apollinaire Abi, Nicolas Bahier, Marco Sukhatme |
| Repository                     | https://github.com/nick-bahier/p17_koijen_levy_2026                  |
| Pipeline Web Page               | <a href="https://nick-bahier.github.io/p17_koijen_levy_2026/">Pipeline Web Page</a> |
| Date of Last Code Update        | 2026-12-09 08:08:15 UTC           |
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [nick-bahier/p17_koijen_levy_2026:ciq_transcript_events](cb/dataframes/nick-bahier--p17_koijen_levy_2026/ciq_transcript_events.md)<br>  [nick-bahier/p17_koijen_levy_2026:clean_events](cb/dataframes/nick-bahier--p17_koijen_levy_2026/clean_events.md)<br>  [nick-bahier/p17_koijen_levy_2026:clean_events_funnel](cb/dataframes/nick-bahier--p17_koijen_levy_2026/clean_events_funnel.md)<br>  [nick-bahier/p17_koijen_levy_2026:compustat_eps](cb/dataframes/nick-bahier--p17_koijen_levy_2026/compustat_eps.md)<br>  [nick-bahier/p17_koijen_levy_2026:compustat_sic](cb/dataframes/nick-bahier--p17_koijen_levy_2026/compustat_sic.md)<br>  [nick-bahier/p17_koijen_levy_2026:crsp_daily](cb/dataframes/nick-bahier--p17_koijen_levy_2026/crsp_daily.md)<br>  [nick-bahier/p17_koijen_levy_2026:crsp_vti_daily](cb/dataframes/nick-bahier--p17_koijen_levy_2026/crsp_vti_daily.md)<br>  [nick-bahier/p17_koijen_levy_2026:extension_r2_by_week](cb/dataframes/nick-bahier--p17_koijen_levy_2026/extension_r2_by_week.md)<br>  [nick-bahier/p17_koijen_levy_2026:ibes_statsum_quarterly](cb/dataframes/nick-bahier--p17_koijen_levy_2026/ibes_statsum_quarterly.md)<br>  [nick-bahier/p17_koijen_levy_2026:link_ccm_link](cb/dataframes/nick-bahier--p17_koijen_levy_2026/link_ccm_link.md)<br>  [nick-bahier/p17_koijen_levy_2026:link_ciq_gvkey](cb/dataframes/nick-bahier--p17_koijen_levy_2026/link_ciq_gvkey.md)<br>  [nick-bahier/p17_koijen_levy_2026:link_ibes_crsp_link](cb/dataframes/nick-bahier--p17_koijen_levy_2026/link_ibes_crsp_link.md)<br>  [nick-bahier/p17_koijen_levy_2026:live_prices](cb/dataframes/nick-bahier--p17_koijen_levy_2026/live_prices.md)<br>  [nick-bahier/p17_koijen_levy_2026:live_vti_daily](cb/dataframes/nick-bahier--p17_koijen_levy_2026/live_vti_daily.md)<br>  [nick-bahier/p17_koijen_levy_2026:lm_scores](cb/dataframes/nick-bahier--p17_koijen_levy_2026/lm_scores.md)<br>  |


**Build Commands:**
```
doit
```



FINM 32800, Data Pipelines for Quantitative Research.
Ujan Banerjee, Apollinaire Abi, Nicolas Bahier, Marco Sukhatme.

Project site (ChartBook): https://nick-bahier.github.io/p17_koijen_levy_2026/

## About this project

We replicate and extend Koijen, Ralph S. J., and Bradford Levy, "Assessing the
Benefits of Optimized Agentic AI Systems for Asset Pricing," working paper,
2026 ([SSRN 6474601](https://ssrn.com/abstract=6474601),
[NBER w35431](https://www.nber.org/papers/w35431), BFI WP 2026-100).

The paper builds a real-time, out-of-sample benchmark: how much of the
cross-section of one-day earnings-announcement returns can a language model
explain from the earnings call transcript, using only information available at
announcement time? The earnings surprise alone explains 5 percent. Off-the-shelf
models reach 7 to 11 percent, and prompt-optimized systems approach 17 percent.

- **Replication.** Calendar 2025Q4 announcements (October to December 2025),
  the paper's sample period (1,849 events in the paper, about 2,700 in ours). We
  rebuild Table 1 (data), Table 2 (full transcripts), Table 3 (summaries), Table 5
  (early/late split) and Table 6 (GEPA prompt optimization, evaluated out of sample on
  the late weeks).
- **Update.** The same pipeline, frozen, on the most recent earnings season for
  which all sources have data: announcements from July to August 2026 (labeled
  2026Q3). I/B/E/S on WRDS ends on 2026-08-20 and Capital IQ on 2026-11-14, so
  October to December 2026 has no analyst consensus. The update is run after the
  fact, not live.

## Extension

This section records the extension agreed at the consultation on
November 17, 2026. It is what the extension is graded against.

1. **Overnight versus intraday returns.** The paper scores every system on the
   close-to-close return, but most calls happen before the open or after the
   close, so much of the reaction occurs overnight, before anyone who read the
   transcript could trade. We split each announcement return into overnight
   and intraday legs using CRSP open prices,
   `1 + r_cc = (1 + r_on)(1 + r_id)`, with `r_on = P_open,t / P_close,t-1 - 1`
   and `r_id = P_close,t / P_open,t - 1`. We rerun Tables 2, 5 and 6 on each
   leg, plus the drift over the following five days. Calls made during trading
   hours are reported separately. A ChartBook page tracks the overnight and
   intraday R² through the 2026 season.
2. **Classical sentiment comparison.** At the instructor's request we add a
   classical, dictionary-based sentiment measure (Loughran–McDonald word
   lists) as a third system next to the earnings surprise and the language
   model. We compare it head to head with the paper's LLM results, on the same
   sample and on each return leg.
3. **Older models only.** At the instructor's request we do not run Claude
   Opus 4.5. All language-model results use the paper's older, cheaper models
   (Gemini 2.5 Flash-Lite and GPT-5 nano) and are compared against the paper's
   results for those models. Tables 4 and 7, which require Opus 4.5, are not
   replicated. Google has closed Gemini 2.5 Flash-Lite to new users ("no longer
   available to new users", December 2026), so we run its successor in the same
   low-cost tier, `gemini-3.1-flash-lite`, and compare it with the paper's
   Gemini 2.5 Flash-Lite results on the ordering of systems and the
   complementarity with the surprise. GPT-5 nano is pinned to the snapshot
   `gpt-5-nano-2025-08-07`.

**Success criteria.** The replication keeps the paper's ordering of systems
and the complementarity of the LLM prediction with the surprise, inside the
paper's 99 percent bootstrap intervals, with tolerances fixed before seeing
results. Every live prediction is timestamped before the open of its event
day. Overnight and intraday R² are each reported with a bootstrap interval.

## Quick Start

You need Python 3.12, a WRDS account with access to CRSP, Compustat, I/B/E/S and Capital IQ
transcripts, and a LaTeX distribution (TeX Live or MacTeX) on your path. With TinyTeX, also
run `tlmgr install underscore`, a package the report needs that TinyTeX leaves out.

1. Create and activate a virtual environment, upgrade pip, then install the dependencies:
   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   pip install --upgrade pip
   pip install -r requirements.txt
   ```
   Upgrading pip first avoids most install problems. `requirements.txt` pins `bcrypt<5.1`
   because that package's newest release has no macOS wheel for some Pythons, and pip then
   fails with "can't find Rust compiler". If you still see that error, install Rust from
   https://rustup.rs and rerun the last command.
2. Copy `.env.example` to `.env` and fill in your WRDS username. The language-model keys
   are only needed to make new predictions; the committed prediction logs are enough to
   rebuild every table. `.env` is git-ignored and must never be committed.
3. Run the pipeline:
   ```bash
   doit
   ```
   The first WRDS connection asks for your WRDS password and offers to save it in `~/.pgpass`.
   The pulls take a few minutes each, and the live-price pull downloads from Yahoo Finance.

`doit` runs these tasks, in dependency order. Run one with `doit <task>`.

| Task | What it does |
|---|---|
| `pull_ciq_transcripts`, `pull_ibes`, `pull_links` | Capital IQ call metadata, I/B/E/S consensus snapshots, and the identifier links |
| `pull_crsp_daily`, `pull_compustat_sic`, `pull_live_prices` | CRSP prices and VTI, SIC codes and industries, Yahoo prices for 2026 |
| `pull_compustat_eps` | Compustat EPS, to check the I/B/E/S actuals |
| `clean_events` | Links everything into one row per announcement, with returns |
| `create_tables`, `create_figures` | Table 1 and its scorecard, and the validation tables and figure, in `_output/` |
| `pull_transcript_text` | Transcript text of the cleaned events, cached in `DATA_DIR` and never committed |
| `notebook` | Executes the data tour notebook for the ChartBook site |
| `predictions` | Rebuilds the prediction tables from the frozen logs in `data_manual/predictions/`, with no API calls |
| `tables23`, `tables56` | Tables 2 and 3, and Tables 5 and 6, each built once its prediction logs exist |
| `lm_dictionary`, `lm_scores`, `sentiment` | The Loughran-McDonald tone scores and their comparison with the surprise and the models |
| `extension_legs`, `extension_by_week` | Tables 2, 5 and 6 on the overnight, intraday and 5-day drift returns, and the R² tracker by reporting week |
| `site` | Builds the ChartBook site into `docs/` |
| `report` | Compiles the report to `OUTPUT_DIR/report.pdf` |
| `run_pytest` | Runs the test suite |

To build the report alone, run `doit report`. The PDF is written to `OUTPUT_DIR/report.pdf` (default `_output/report.pdf`).

Run the tests on their own with `pytest`. Tests marked `wrds` read the environment and
are skipped unless `WRDS_USERNAME` is exported, which is how they run in GitHub Actions:
`WRDS_USERNAME=<your username> pytest` runs them against your pulled data.

## Configuration

- `.env` holds secrets and machine facts only: `WRDS_USERNAME`, `DATA_DIR`,
  `OUTPUT_DIR`, `GEMINI_API_KEY`, `OPENAI_API_KEY`.
- `src/settings.py` holds the analysis dates (`START_DATE`, `END_DATE`, the replication
  and update windows and the reporting-week anchors) as committed constants, never read
  from `.env`, so two people building the same commit get the same results.

## Data sources

| Source | WRDS library | Used for |
|---|---|---|
| Capital IQ transcripts | `ciq_transcripts` | Earnings call text, call times and the time each transcript was created (coverage through 2026-11-14) |
| I/B/E/S | `tr_ibes` | Consensus and actual EPS (coverage through 2026-08-20) |
| Identifier links | `wrdsapps`, `ciq_common`, `crsp` | Join I/B/E/S, Capital IQ and CRSP |
| CRSP daily | `crsp` | Open and close prices, returns, VTI market proxy (through 2025-12-31) |
| Compustat | `comp` | SIC codes for Fama-French 12 industries, and quarterly EPS for the I/B/E/S check |
| Yahoo Finance (`yfinance`) | (none) | Daily prices for the 2026Q3 update season, since CRSP ends in December 2025 |
| Loughran-McDonald dictionary | (none) | Classical sentiment |

## Repository layout

| Path | Contents |
|---|---|
| `src/pull_*.py` | Data pulls, one source per file |
| `src/clean_events.py` | Data cleaning into the tidy event dataset |
| `src/sentiment_lm.py` | Loughran-McDonald tone scores |
| `src/create_tables.py`, `src/create_figures.py` | Table 1, the data validation tables and figures |
| `src/predict_llm.py`, `src/llm_client.py`, `src/gepa.py` | Model calls and GEPA prompt optimization, run only by hand into the frozen logs; `doit` only reads the logs |
| `src/regression.py`, `src/tables23.py`, `src/tables56.py` | The ranked R² regressions with bootstrap intervals, and Tables 2, 3, 5 and 6 |
| `src/extension_legs.py`, `src/extension_by_week.py` | The extension: Tables 2, 5 and 6 on each return leg, and the R² tracker by week |
| `src/tolerances.py`, `src/test_replication_tables23.py`, `src/table56_checks.py` | Replication criteria fixed before the results: Table 1 and the data; Tables 2 and 3; Tables 5 and 6 |
| `src/build_report.py` | Writes every number in the report from the outputs and compiles it |
| `src/paper_values.py` | The paper's published numbers, transcribed before computing ours |
| `src/test_*.py` | Unit and validation tests |
| `reports/` | LaTeX report |
| `docs_src/` | ChartBook site sources |
| `reference/` | Assignment brief, pitch and feedback, course instructions and rubric, project previews (the paper is linked above, not committed) |
| `_data/`, `_output/` | Generated by the pipeline, git-ignored |

Files that pull from an external source start with `pull_`; functions that load
cached data from `_data` start with `load_`.

## Team workflow

Every change goes through a pull request reviewed by another member before it
is merged. Each member authors at least one merged pull request and reviews at
least one written by a teammate.

## Formatting

```bash
ruff format . && ruff check --select I --fix . && ruff check --fix .
```

## Results and known limits

The report (`_output/report.pdf`) states every result with its 99 percent bootstrap
interval; the short version is:

- **Replication (Tables 2 and 3).** The paper's complementarity holds: adding either
  model's prediction to the surprise raises R² over the better single signal, and the
  Gemini prediction alone explains more of the ranked return than the surprise. GPT-5 nano
  alone explains less than the surprise, unlike in the paper. Most R² values
  lie inside the paper's 99 percent intervals; the misses are recorded as expected failures
  in `src/test_replication_tables23.py`.
- **Tables 5 and 6.** All 2025Q4 values lie inside the paper's intervals, but the prompts
  optimized with GEPA do not beat our baseline prompt on the late 2025Q4 calls. Applied
  unchanged to 2026Q3 they do beat it. In every case the optimized values lie inside the
  baseline's 99 percent interval, as they do in the paper.
- **Update (2026Q3).** The complementarity held up in July and August 2026, with the same
  frozen prompts and models.
- **Extension.** Almost all of what the surprise and the models explain is in the overnight
  return, priced by the open; the intraday and five-day drift R² are close to zero. Dictionary
  tone adds almost nothing to the surprise or to the model prediction.

- Table 1 is rebuilt for 2025Q4 and compared cell by cell with the paper's, using
  tolerances committed before our results. The scorecard in `_output/` shows the share of
  cells within tolerance by statistic family: the surprise-return R2 matches the paper,
  while event counts and surprise statistics do not.
- Our 2025Q4 sample is about 47 percent larger than the paper's 1,849 events, because
  I/B/E/S and Capital IQ cover more small, low-priced firms than the paper's real-time
  feed. The filter-by-filter table shows where events are lost.
- The update season is July to August 2026, not October to December, because I/B/E/S
  on WRDS ends on 2026-08-20. Capital IQ transcripts reach WRDS about three weeks late,
  so every 2026 result is computed after the fact.
- Reporting week 1 is anchored to the week of 2025-10-06, inferred from the paper's
  Table 1 after seeing it.
