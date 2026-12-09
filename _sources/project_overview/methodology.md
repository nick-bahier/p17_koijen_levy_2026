# Methodology

## The event sample

- An event is a firm's earnings call matched to its I/B/E/S actual and consensus EPS. Calls
  are linked to CRSP and Compustat through the WRDS identifier links.
- Event-date rule. A call before the open or during trading hours belongs to that trading day.
  A call after the 4:00 pm close belongs to the next trading day, when its news can first be
  traded.
- The surprise is actual minus consensus EPS, divided by the last close before the event day.
- The return is the event-day return minus the same day's return on VTI, the market proxy.
- Each cleaning filter records how many events it removes, and the funnel is a table in the
  report and a dataframe on this site.

## Explaining returns

- Systems are compared through the R² of regressions of the return on the surprise and the
  model's prediction. Returns and the surprise are converted to percentile ranks within the
  season, as in the paper; the model's prediction enters as given, a return in percent. In the
  extension tables, ranks are taken over the whole season before the sample is split by call
  time.
- Every R² comes with the paper's 99 percent bootstrap interval, from resampling events.
- Within a table, every cell uses the same events, so systems are compared on identical calls.
- Table 5 splits the season into early and late announcers. Table 6 trains the prompt on the
  early calls only and scores it on the late calls.

## Predictions

- Two models are run: `gemini-3.1-flash-lite` at temperature 0, and GPT-5 nano
  (`gpt-5-nano-2025-08-07`) at its default temperature, the only one it accepts. The paper's
  Gemini 2.5 Flash-Lite is closed to new users, so we run its successor in the same low-cost
  tier. Claude Opus 4.5 is not run.
- Model predictions are made once and saved as frozen logs in `data_manual/predictions/`, with
  the model identifier, prompt, temperature and request and reply times. `doit` rebuilds every
  table from these logs without calling an API.
- Live mode keeps only replies returned before the event day's open.

## The extension

- Return legs. For each event day, with open $O_t$, close $C_t$ and CRSP total return $R_t$,
  the intraday return is $C_t/O_t - 1$ and the overnight return is $(1+R_t)\,O_t/C_t - 1$,
  so the two compound exactly to the close-to-close return. Splits and dividends fall in the
  overnight leg. Each leg is adjusted by the same leg of VTI.
- The 5-day drift is the compounded return over the five trading days after the event day,
  minus the same for VTI.
- Dictionary tone is (positive minus negative words) divided by (positive plus negative words),
  on the full call, the prepared remarks and the Q&A.

## Caveats

- Our 2025Q4 sample has more events than the paper's (2,726 against 1,849), with more small,
  low-priced firms. Counts, prices and surprise statistics differ for that reason, and the
  Table 1 scorecard reports every cell.
- Transcripts reach WRDS about three weeks after the call, so the 2026 update is computed after
  the fact rather than in real time.
- The models' knowledge cutoffs are January 2025 (`gemini-3.1-flash-lite`) and May 2024 (GPT-5
  nano), both before either season, so neither model can have seen the returns it predicts.
- CRSP on WRDS ends in December 2025, so every 2026 price comes from Yahoo Finance. Where the
  two overlap, the daily returns agree within the tolerance tested in `test_event_returns.py`.
  Yahoo returns slightly different coverage from one pull to the next (2,638 to 2,645 events
  for 2026Q3 across our machines), so the update's sample size depends on the pull date.
- For calls during trading hours the earnings release usually comes before the open, so the
  call-time split separates the transcript from the open but not the surprise.
