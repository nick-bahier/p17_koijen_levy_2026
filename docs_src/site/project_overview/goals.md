# Goals

## The paper's claim

Koijen and Levy (2026) build a real-time benchmark for language models in asset pricing. Each
model reads an earnings call and predicts the stock's return on the day the news becomes
tradable, before that return is known. On the 2025Q4 earnings season, the earnings surprise
alone explains about 5 percent of the cross-section of announcement returns, off-the-shelf
models explain more, and models with optimized prompts explain the most. The surprise and the
model are complementary, since together they explain more than either does alone.

## Objectives

1. Rebuild the 2025Q4 benchmark sample from WRDS, with the paper's event-date rule, the
   market-adjusted one-day return and the surprise as a percent of price (Table 1).
2. Replicate Table 2 (full transcripts), Table 3 (each model's own summaries), Table 5 (early
   against late announcers) and Table 6 (optimized prompts). Tables 4 and 7 are not
   replicated: both need Claude Opus 4.5, which we do not run, as agreed at the consultation.
3. Update the same tables on the 2026Q3 season with the frozen prompts and models, and say
   whether the result held up.
4. Extension, agreed at the consultation on November 17, 2026.
   - Split each announcement return into its overnight leg (previous close to the open) and its
     intraday leg (open to close), add the drift over the next five trading days, and rerun
     Tables 2, 5 and 6 on each. The paper scores the close-to-close return, and most calls
     happen outside trading hours, so this measures how much of a model's R² is left for
     someone who can trade only after the open.
   - Add a classical dictionary tone measure (Loughran and McDonald 2011) as a third signal next
     to the surprise and the models.

## Success criteria

- The ordering of systems and the complementarity with the surprise hold inside the paper's 99
  percent bootstrap intervals. Point estimates are not the standard, since model outputs are
  stochastic and the models change.
- Every replication tolerance is committed before our results exist. Those for Table 1 and
  the data validation are in `src/tolerances.py`, those for Tables 2 and 3 in
  `src/test_replication_tables23.py`, and those for Tables 5 and 6 in `src/table56_checks.py`.
- Three Tables 2 and 3 checks miss their bound: GPT-5 nano's full-transcript R², the Gemini
  plus surprise R² on summaries, and GPT-5 nano's summary length ratio. Each is recorded as an
  expected failure with its measured value, and the bounds are unchanged.
- Every prediction is logged with its model, prompt, temperature and timestamps, and the
  tables are rebuilt from those frozen logs with no API calls.
- The overnight and intraday R² are each reported with a bootstrap interval, on the same
  events as the close-to-close R².
- `doit` runs end to end from a clean clone by following the README.
