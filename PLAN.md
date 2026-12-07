# P17 Work Plan

Koijen and Levy (2026), *Assessing the Benefits of Optimized Agentic AI Systems for Asset Pricing*.
Scope is set by the files in `reference/` and the Extension section of `README.md`:

| File | What it is |
|---|---|
| `reference/01_assignment_brief.md` | The original P17 project assignment |
| `reference/02_paper_koijen_levy_2026.pdf` | The paper (BFI WP 2026-100, July 2026) |
| `reference/03_pitch_and_feedback.md` | Our consultation pitch and the instructor's feedback |
| `reference/04_course_instructions_and_rubric.pdf` | Final project instructions and grading rubric |
| `reference/05_course_project_previews.pdf` | What a finished project looks like |

The work is split into four parts of roughly equal weight. Each part owns one slice of the data
pipeline, part of the replication, part of the update or extension, its own tests, and one piece of
the report or site. The name next to each part is a placeholder, so swap parts freely. Everyone must
still understand the whole project, because the final meeting questions each of us on any part.

## Scope at a glance

| Brief task | In scope? | Owner |
|---|---|---|
| Build the 2025Q4 benchmark dataset and Table 1 | Yes | Part 2 |
| Table 2: full transcripts, surprise alone and jointly | Yes, Gemini 2.5 Flash-Lite and GPT-5 nano | Part 3 |
| Tables 3–4: summaries preserve the signal at lower cost | Table 3 yes; **Table 4 no** (needs Opus 4.5) | Part 3 |
| Table 5: early versus late split | Yes | Part 4 |
| Tables 6–7: optimization evaluated on the late weeks | **Table 6 (GEPA) yes; Table 7 (ACE) no** (needs Opus 4.5) | Part 4 |
| Update: frozen pipeline on 2026Q3 (Jul–Aug 2026), timestamped predictions | Yes | Part 3 |
| Register with the explainingmarkets.ai competition if open | Yes | Part 3 |
| Extension: overnight versus intraday R² | Yes | Part 1 |
| Extension: classical sentiment comparison (instructor) | Yes | Part 4 |

## Key dates

Only two dates are set by the course:

| Date | What |
|---|---|
| ≥ 24 h before the meeting | Email the repo link. The main branch at that moment is what gets graded |
| By Fri Dec 11 | Final presentation (one person books for the group) |

One ordering matters for grading: the replication tolerances in the tests must be committed
**before** any of our own numbers exist (rubric: "fix the tolerance before you see your results").

## Data contract

These are the two tidy tables that connect the parts. Agree on them first so all four parts can be
built in parallel against a small synthetic sample.

**`clean_events.parquet`**: one row per announcement, for both seasons. Built by Part 2, with return
columns from Part 1.

| Column | Meaning |
|---|---|
| `event_id`, `permno`, `gvkey`, `ticker`, `ibes_ticker`, `keydevid` | Identifiers (`keydevid` is the Capital IQ call id and replaces `transcript_id`: a call has several transcript versions) |
| `call_time_et`, `transcript_available_at_utc` | When the call happened, and when the transcript reached our source (lag measurement) |
| `event_date`, `session` | Trading event date (paper Eq. 5), and `pre_open` / `intraday` / `post_close` |
| `season`, `week`, `half` | `2025Q4` or `2026Q3`, reporting week 1–6, and `early` or `late` (Table 5 split) |
| `ff12` | Fama–French 12 industry |
| `price_pre`, `eps_actual`, `eps_consensus`, `surprise_pct`, `coverage`, `dispersion` | Surprise inputs and Table 1 Panel C |
| `r_cc`, `r_on`, `r_id` | Stock return, close-to-close and by leg |
| `r_m`, `r_m_on`, `r_m_id` | VTI return, close-to-close and by leg |
| `r_abn`, `r_abn_on`, `r_abn_id`, `drift_5d` | Market-adjusted returns by leg, and the 5-day post-event drift |

**`predictions.parquet`**: one row per (event, system). Written by Parts 3 and 4.

| Column | Meaning |
|---|---|
| `event_id`, `system` | e.g. `gemini_full`, `gemini_summary`, `gpt5nano_summary`, `gemini_gepa_mse`, `lm_tone` |
| `model_id`, `prompt_id`, `prompt_sha256`, `temperature` | Exact model and prompt used |
| `input_type`, `input_tokens`, `output_tokens`, `cost_usd` | Full transcript or summary, and its size and cost (Table 3 cost claim) |
| `requested_at_utc`, `returned_at_utc` | Timestamps; for the live season these must come before the event-day open |
| `prediction` | Scalar prediction ĝ |

**Frozen prediction log.** Model output is random and costs money, and the instructor may not have
our API keys. The prediction scalars and their metadata, with no transcript text or summaries, are
committed in `data_manual/predictions/`. `doit` reads them by default and calls the APIs only when
asked to. For the live season, the commit time of each log is our proof that the prediction came
before the return.

---

## Part 1: Market data, return legs, and the overnight/intraday extension
**Owner:** Ujan Banerjee, `ujan9837` (placeholder)

- **Pipeline:** `pull_crsp_daily.py` (CRSP daily `openprc`, `prc`, `ret`, `cfacpr`, plus VTI), `pull_compustat_sic.py` (SIC → FF12), and `pull_live_prices.py` (free API for 2026, since CRSP lags).
- **Return construction:** close-to-close, overnight and intraday legs adjusted for splits and distributions, VTI market adjustment, and the 5-day drift. Applied to both seasons.
- **Extension (core):** rerun Tables 2, 5 and 6 on the overnight leg, the intraday leg and the 5-day drift, each R² with a bootstrap interval. Report intraday-hours calls separately.
- **Tests and validation:**
  - unit test of the return split on hand-built prices
  - overnight × intraday compounds to close-to-close within a fixed tolerance
  - every event day has a CRSP open price
  - CRSP returns match the live price source on days where both exist
- **Site:**
  - Build the ChartBook site and publish it on GitHub Pages.
  - Register raw and cleaned dataframes with their sources so the lineage reads off the sidebar. Naming: raw pulls keep the vendor's name, cleaned tables are `clean_*`, and derived tables are named for what they are.
  - Add the page tracking overnight and intraday R² through the 2026 season.
- **Rubric:** Extension (shared), Data validation (shared), ChartBook site.

## Part 2: Earnings events, Table 1, and data validation
**Owner:** Apollinaire Abi, `AigleBlanc` (placeholder)

- **Pipeline:** `pull_ibes.py` (consensus and actual EPS), `pull_ciq_transcripts.py` (text, call times, publication times), and `clean_events.py`, which merges everything into `clean_events.parquet` for **both** 2025Q4 and 2026Q3 (cleaning only, no analysis).
- **Event construction:** event-date rule, reporting weeks, early/late split, surprise as % of price, coverage, dispersion, and 1%/99% winsorizing.
- **Replication:** **Table 1** Panels A–C, and the 2026Q3 Table 1 for the update. Counts are tested against `paper_values.py` (1,849 total, 850 in week 5, and 361 / 319 / 300 in Business Equipment / Health / Finance), within a tolerance that allows for I/B/E/S and Capital IQ coverage differing from the paper's Benzinga feed.
- **Validation (owns the required exhibits; each caption says what the check found and what it means for trusting the results):**
  - I/B/E/S EPS reconciles with Compustat EPS
  - a filter-by-filter observation count table: each filter removes about as many events as expected
  - a coverage-through-time figure with no unexplained breaks
  - a measurement of how long CIQ transcripts take to appear (done, see "CIQ findings" below): a table by call session, plus a dated log of how far WRDS trails real time
- **CI fixture:** a small synthetic events sample, not real data, so the non-WRDS tests run in GitHub Actions.
- **Site:** the required Jupyter notebook, in the style of HW 1 Guide D. It tours the cleaned data and walks through the main analysis.
- **Rubric:** Replication (Table 1), Data validation, ChartBook notebook.

**CIQ findings (checked on WRDS, 2026-12-05).** These shape the pulls and the update:

- Use `ciq_transcripts.wrds_transcript_detail`, filtered to `keydeveventtypename = 'Earnings Calls'`. Each call has several versions (Spellchecked, Edited, Proofed, EV, Audited), so key on `keydevid` and take the earliest creation time as the moment a transcript first existed.
- Transcript text is a separate pull, `pull_transcript_text.py`, run after `clean_events` (`doit pull_transcript_text`): one row per component of the **earliest created version** of each call, keyed on `keydevid`, with the component-type and speaker-type lookup tables. Part 3 reads it with `load_transcript_text()` and `assemble_transcripts()`; Part 4 uses the component-type ids to separate prepared remarks from the Q&A.
- The table has `companyid` but no `gvkey`, so the events need a `companyid` to `gvkey` link before they can be joined to I/B/E/S and CRSP.
- Coverage runs through **2026-11-14** (2,237 earnings calls in October 2026, 3,328 in November, none in December), not through September as the brief says. But I/B/E/S on WRDS ends on **2026-08-20** (latest snapshot 2026-07-16), so October to December 2026 has no consensus and no surprise. The update therefore uses the latest season both sources cover, July to August 2026 (**2026Q3**), with reporting week 1 anchored to 2026-07-06.
- WRDS trails real time by about three weeks (latest call Nov 14, latest transcript created Nov 15, checked Dec 5). It cannot supply live transcripts.
- Lag for October to December 2025 calls (7,139 calls worldwide, before matching to our sample): median 2.1 hours, 90th percentile 21.3 hours, 90.8% within 24 hours. The share with a transcript before the next open is 60.3% overall, 41.6% for pre-open calls (4,179), 79.8% for post-close (1,585) and 94.8% for intraday (1,375). One call has a transcript created before the call. These figures are recomputed on the matched sample for the report.

## Part 3: LLM predictions, Tables 2–3, and the live 2026 update
**Owner:** Nicolas Bahier, `nick-bahier` (placeholder)

- **Pipeline:**
  - `predict_llm.py` runs Gemini 2.5 Flash-Lite and GPT-5 nano on full transcripts and on their own summaries.
  - It writes the frozen prediction log described above, with exact model ids, prompts, temperature, timestamps, tokens and cost.
  - Its API wrapper is shared with Part 4's GEPA step, so merge it early.
- **Replication:**
  - **Table 2** (full transcripts) and **Table 3** (summaries): each model alone and jointly with the surprise. The result to reproduce is that the model and the surprise are complementary.
  - Measure the summary-to-transcript length ratio (paper: about 28×) and the cost per season, which backs the "fraction of the cost" claim.
- **Update:**
  - Run the frozen pipeline on the 2026Q3 events (July to August 2026, where both I/B/E/S and CIQ have data) and report Tables 1–3 and 5. Say in the report why the update is not October to December 2026.
  - Apply the 2025-trained GEPA prompt from Part 4, unchanged, to 2026Q3. That is a clean out-of-sample test of the optimization.
  - State in a sentence or two whether the paper's result held up.
  - Register the system with the explainingmarkets.ai competition if it has opened.
- **Tests:**
  - every live prediction is timestamped before the open of its event day
  - prompts are frozen (checked by hash)
  - replication tests for Tables 2–3 compare to `paper_values.py` with tolerances committed before results
- **Rubric:** Replication (Tables 2–3), Update.

## Part 4: Regressions, Table 5–6 optimization, sentiment comparison, and the report
**Owner:** Marco Sukhatme, `msukhatme` (placeholder)

- **Shared module:** a regression module for OLS on percentile ranks (paper Eq. 8) with 1,000-draw 99% bootstrap intervals. It is used by every table, so merge it first, with unit tests on cases where the answer is known.
- **Replication:**
  - **Table 5:** early (1,032) versus late (817)
  - **Table 6:** GEPA prompt optimization of Gemini, trained on the early weeks only and evaluated on the late weeks. Training and evaluation weeks are never mixed, and a test checks that no late-week event reaches the optimizer.
  - Both are tested against `paper_values.py` with tolerances committed before results.
- **Extension (instructor feedback):**
  - `sentiment_lm.py` computes Loughran–McDonald tone for the full call, the prepared remarks and the Q&A.
  - It is compared head to head with the surprise and the LLMs: alone, with the surprise and with the LLM, on each return leg.
  - The tone function has a unit test on hand-written text.
- **Report:** `reports/report.tex` is one LaTeX document.
  - It gives a high-level overview: where we succeeded, where the challenges were, and which data sources we used.
  - It contains every table and figure the code produces, each with a caption saying what to take from it.
  - Every number in it is generated by code, and it contains no code snippets.
  - Each part writes its own `.tex` tables and figures to `_output/`; Part 4 assembles them and owns the `doit` task that compiles the report.
- **Rubric:** Replication (Tables 5–6), Extension (shared), Report.

## Dependencies between parts

| Needs | From |
|---|---|
| Regression module | Part 4 |
| Event-date rule and event list (to know which transcripts to score) | Part 2 |
| Returns by leg | Part 1 |
| LLM API wrapper (for GEPA) | Part 3 |
| Every table and figure as `.tex` / `.png` in `_output/` | All |

---

## Shared responsibilities

Each owner wires their own `dodo.py` tasks, registers their dataframes and charts in
`chartbook.toml`, and writes docstrings for every file and function. Each test has a stated
purpose; we don't add repetitive ones. On top of that:

| Item | Who |
|---|---|
| `.env` secrets, `settings.py` dates, `requirements.txt` | Everyone keeps these current; Part 3 checks before freeze |
| GitHub Actions passing on every PR (WRDS tests skipped in CI) | Everyone; the PR author fixes what they broke |
| Clean-clone test: fresh clone → README → `doit` on a new machine | All four, each on their own machine, before submission |
| No `.env` or API keys anywhere in Git history | Everyone; the reviewer checks every PR |
| Book the presentation and email the repo link ≥ 24 h ahead | Part 1 owner |

## Pull-request rules

Each part lands as **at least two PRs**: data first, then analysis. No one pushes to `main` directly.
Each PR is reviewed and merged by someone other than its author. The review rotation guarantees
every member authors at least one merged PR and reviews at least one written by a teammate:

| Author | Reviewer |
|---|---|
| Part 1 | Part 2 |
| Part 2 | Part 3 |
| Part 3 | Part 4 |
| Part 4 | Part 1 |

## Rubric coverage

| Rubric item (points) | Parts |
|---|---|
| Replication (20) | 2 (Table 1), 3 (Tables 2–3), 4 (Tables 5–6) |
| Update (10) | 3, using 1's live prices and 2's 2026 events |
| Data validation (10) | 2 (table + figure), 1 (return and price checks) |
| Extension (30) | 1 (overnight/intraday), 4 (classical sentiment) |
| Report and site (9) | 4 (LaTeX), 1 (site), 2 (notebook) |
| Engineering (36) | Everyone, per the shared table above |
| Individual contribution (35) and presentation (50) | Each person; know every part, not just your own |

## Presentation preparation

The meeting is 30 minutes, about seven minutes of individual questions per person, on any part of
the project. Expect questions on the paper's economics, each data source and filter, design choices
and test tolerances, the extension's users and limits, and how `doit` decides what reruns. Before the
meeting each person explains another person's part to the group, and we answer the example questions on
`reference/05_course_project_previews.pdf` for our own project.

## Risks to raise early

- **Timing of the live run.** WRDS trails real time by about three weeks for CIQ and has no
  I/B/E/S data after 2026-08-20, so neither can feed a live run: the 2026Q3 update is a frozen,
  after-the-fact run. Ask the instructor whether that counts as the update. Even with live transcripts, only 42%
  of pre-open calls have one before that day's open (80% post-close, 95% intraday).
- **Transcript coverage (resolved, partial).** `ciq_transcripts` runs through 2026-11-14, not
  through September as the brief says, but I/B/E/S ends on 2026-08-20. The update is the July to August
  2026 season (2026Q3); the reporting-week anchors are in `settings.FIRST_REPORTING_MONDAY`.
- **Sample size.** I/B/E/S and Capital IQ coverage differ from the paper's Benzinga feed, so we will
  not hit 1,849 events exactly. The count tolerance is set before we build the sample.
- **Models.** GPT-5 nano or Gemini 2.5 Flash-Lite may be retired. Log exact model ids and judge
  results on the ordering of systems inside the paper's intervals, not on point estimates.
- **Look-ahead bias.** Current models may have seen 2025Q4 returns. Treat the replication as a test
  of the pipeline, and the 2026 run as the test of the models.
- **Table 5–6 inputs.** The paper feeds every model Opus 4.5 summaries. We use each model's own
  summaries, so our levels can differ; say so in the report and in the tolerance comments.
