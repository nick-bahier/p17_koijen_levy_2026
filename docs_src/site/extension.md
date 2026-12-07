# Extension: overnight and intraday returns

The paper scores every system on the close-to-close return. Most earnings calls happen
before the open or after the close, so much of that move happens overnight, before anyone
who read the transcript could trade. We split each event-day return into its overnight
leg (previous close to the open) and its intraday leg (open to close), and also look at
the drift over the five trading days after the event.

## What the pipeline produces

- `extension_r2_by_week` (dataframe and chart): R² of the earnings surprise and of each
  language model on every return leg, using every event up to each reporting week, for
  both seasons. This is the page that tracks the overnight and intraday R² through the
  2026 season.
- Tables 2, 5 and 6 rerun on each return leg, with calls made during trading hours shown
  separately (`src/extension_legs.py`, written to `_output/extension_legs_table*.tex`).

## How to read it

If a signal explains the overnight return but not the intraday one, the market has priced
the call by the open. For a researcher who can read a transcript before the open but
trade only after it, the useful part of a model's R² is its intraday R².

The split by call time is clean for the transcript signal but not for the earnings
surprise. Firms release earnings before the call, usually before the open, and thus for a
call during trading hours the surprise is already public at the open. Its R² for those
calls indeed sits in the overnight leg (0.137) and is zero intraday, and thus any intraday
R² a model has on those calls comes from something other than the surprise.

## How the legs are built

For each event day, with open $O_t$, close $C_t$ and CRSP total return $R_t$:
$r^{id} = C_t / O_t - 1$ and $1 + r^{on} = (1 + R_t) / (1 + r^{id})$, so the two legs
compound exactly to the close-to-close return. Splits and dividends take effect at the
open and therefore fall in the overnight leg. Each leg is adjusted by the same leg of the
market proxy (VTI). See `src/event_returns.py`.
