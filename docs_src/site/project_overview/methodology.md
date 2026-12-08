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

- Returns, the surprise and the model predictions are compared through the R² of regressions
  on percentile ranks within the season, as in the paper. In the extension tables, ranks are
  taken over the whole season before the sample is split by call time.
- Every R² comes with the paper's 99 percent bootstrap interval, from resampling events.
- Within a table, every cell uses the same events, so systems are compared on identical calls.
- Table 5 splits the season into early and late announcers. Table 6 trains the prompt on the
  early calls only and scores it on the late calls.

## Predictions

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
- CRSP on WRDS ends in December 2025, so every 2026 price comes from Yahoo Finance. Where the
  two overlap, the daily returns agree within the tolerance tested in `test_event_returns.py`.
- For calls during trading hours the earnings release usually comes before the open, so the
  call-time split separates the transcript from the open but not the surprise.
