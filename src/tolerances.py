"""Tolerances for the replication and validation tests, fixed before any of our own numbers exist.

Every constant here was decided in advance and committed before the first real pull.
Change a value only with a written reason in the commit message, never to make a test pass.
"""

# --- Replication of the paper's Table 1 ---------------------------------------------------
COUNT_REL_TOL = 0.10  # event counts must be within 10% of the paper (our feeds differ from Benzinga)
COUNT_ABS_FLOOR = (
    3  # but always allow +-3 events, so a cell of 6 does not fail on a single event
)
STAT_REL_TOL = 0.10  # means, SDs and quantiles: 10% of the paper's value ...
# ... or this absolute floor if it is looser. Means near zero (r_abn mean = -0.01) make a pure
# relative band meaningless. Units: dollars, return fraction, percent of price, analysts, dispersion.
STAT_ABS_FLOOR = {
    "price": 0.5,
    "r_abn": 0.01,
    "surprise_pct": 0.10,
    "coverage": 0.5,
    "dispersion": 0.01,
}
R2_ABS_TOL = (
    0.02  # R2 in absolute points: 10% of 0.05 is tighter than the sampling noise
)
MIN_WEEK_N_FOR_STATS = (
    200  # weekly stats and R2 are only compared where the paper has N >= 200
)

# --- Data validation thresholds (tests are added with the validation code) ------------------
EPS_MATCH_ABS_USD = (
    0.05  # I/B/E/S actual vs Compustat EPS counts as matching within $0.05
)
EPS_MATCH_MIN_SHARE = (
    0.75  # street and GAAP EPS differ legitimately, so we only catch gross errors
)
MAX_SHARE_REMOVED = {  # largest share of events each filter may remove
    "no_transcript": 0.10,
    "no_consensus": 0.10,
    "no_price": 0.03,
    "duplicate": 0.05,
}
MAX_TRADING_DAYS_WITHOUT_EVENTS = 2  # between the 5th and 95th percentile event dates
LAG_MAX_NEGATIVE_SHARE = 0.01  # transcripts created before their call
LAG_MIN_SHARE_WITHIN_24H = (
    0.80  # sanity bound, not a blind test: unmatched lags were seen earlier
)


def within(ours, paper, rel=STAT_REL_TOL, floor=0.0):
    """Return True if `ours` is within max(rel * |paper|, floor) of `paper`."""
    return abs(ours - paper) <= max(rel * abs(paper), floor)


def count_within(ours, paper):
    """An event count agrees with the paper's under the committed count tolerance."""
    return within(ours, paper, COUNT_REL_TOL, COUNT_ABS_FLOOR)


def stat_within(ours, paper, variable):
    """A statistic agrees with the paper's; `variable` picks the absolute floor."""
    return within(ours, paper, STAT_REL_TOL, STAT_ABS_FLOOR[variable])


def r2_within(ours, paper):
    """An R2 agrees with the paper's within the committed absolute tolerance."""
    return abs(ours - paper) <= R2_ABS_TOL
