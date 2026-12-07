"""Replication tests for Tables 2 and 3 (LLM predictions, full transcripts and summaries).

TOLERANCES ARE FIXED BEFORE RESULTS
-----------------------------------
Every tolerance below was committed before any language-model prediction was
made for this project. Do not loosen one to make a test pass. If a cell fails,
the report says so and explains why; a tolerance is only worth anything if it
was fixed before the numbers were seen.

What we test, and why
---------------------
The brief and our consultation set the standard: language-model output is
stochastic and models are retired, so we test the ordering of systems and the
complementarity of the model with the earnings surprise, inside the paper's 99%
bootstrap intervals, not point estimates. Opus 4.5 is not run (README,
Extension), so only Gemini 2.5 Flash-Lite and GPT-5 nano are tested.

1. Each R² (surprise alone, model alone, model + surprise) lies inside the
   paper's 99% bootstrap interval for that cell. The interval is the paper's
   own measure of how far a rerun on a comparable sample could land.
2. Complementarity. In OLS, adding a regressor never lowers R², so
   "joint R² > standalone R²" is true by construction and proves nothing.
   Instead we require (a) both coefficients in the joint regression are
   positive, (b) the joint R² beats the better of the two standalone R² by at
   least MIN_JOINT_GAIN, and (c) the surprise coefficient keeps at least
   MIN_S_COEF_RETENTION of its surprise-only value, i.e. the model does not
   simply re-learn the surprise. In the paper the smallest gain is 2.3
   percentage points and the retention is at least 0.82.
3. Summaries preserve the signal for Gemini: its standalone R² on summaries is
   at least MIN_SUMMARY_RETENTION of its full-transcript R² (paper: 0.87).
   GPT-5 nano's summary R² falls to 0.42 of its full-transcript value in the
   paper, so no retention floor is set for it.
4. Summaries are about 28x shorter than the transcript. Each model writes its
   own summaries (the paper's Table 3 used each model's own; the 28x figure is
   for Opus summaries), so we allow a factor of two either way.

Inputs
------
``OUTPUT_DIR/regression_results.parquet``, written by the regression step, one
row per (table, spec), with columns ``table`` ("2" or "3"), ``spec`` (keys as in
``paper_values``: "baseline", "gemini", "gemini+s", ...), ``alpha``, ``s``,
``llm``, ``r2``, ``r2_lo``, ``r2_hi`` and ``n``.

``DATA_DIR/summary_lengths.parquet``, written by ``predict_llm.py``, one row per
(season, event, model), with columns ``season``, ``event_id``, ``model``,
``transcript_words`` and ``summary_words``. The file holds the replication
season and the 2026 update together, so the length check keeps only
``REPLICATION_SEASON`` rows: the update must not change whether the
replication passes.

The tests on our results are marked ``wrds`` (they need the pulled data) and
skipped in CI. The same checks are also run on the paper's own numbers, in CI,
to show that every criterion is satisfiable and was transcribed correctly.
"""

import pandas as pd
import pytest

import paper_values as pv
from settings import config

DATA_DIR = config("DATA_DIR")
OUTPUT_DIR = config("OUTPUT_DIR")

# ---------------------------------------------------------------------------
# Tolerances. Fixed before results; see the module docstring.
# ---------------------------------------------------------------------------
MIN_JOINT_GAIN = 0.01  # joint R² beats the better standalone R² by >= 1 pp
MIN_S_COEF_RETENTION = 0.50  # joint surprise coef >= 50% of surprise-only coef
MIN_SUMMARY_RETENTION = 0.50  # Gemini summary R² >= 50% of full-transcript R²
COMPRESSION_RATIO_BOUNDS = (
    pv.SUMMARY_COMPRESSION_RATIO / 2,
    pv.SUMMARY_COMPRESSION_RATIO * 2,
)  # median transcript/summary length ratio in [14, 56]

REPLICATION_SEASON = "2025Q4"  # the paper's sample; the update is excluded

MODELS = ["gemini", "gpt5nano"]
TABLES = {"2": pv.TABLE2, "3": pv.TABLE3}
CELLS = [
    (t, spec)
    for t in TABLES
    for spec in ["baseline", *MODELS, *(f"{m}+s" for m in MODELS)]
]
PAIRS = [(t, m) for t in TABLES for m in MODELS]


# ---------------------------------------------------------------------------
# Checks. Each returns None when the criterion holds, or a message saying why not.
# ---------------------------------------------------------------------------
def r2_outside_paper_interval(table, spec, r2):
    """Fail if our R² for a cell lies outside the paper's 99% interval."""
    lo, hi = TABLES[table][spec]["r2_ci"]
    if not lo <= r2 <= hi:
        return f"Table {table} {spec}: R² {r2:.3f} outside paper interval [{lo}, {hi}]"
    return None


def not_complementary(baseline, model, joint):
    """Fail unless the model and the surprise each add to the other (criterion 2)."""
    if joint["s"] <= 0 or joint["llm"] <= 0:
        return f"joint coefficients not both positive (s={joint['s']:.3f}, llm={joint['llm']:.3f})"
    gain = joint["r2"] - max(baseline["r2"], model["r2"])
    if gain < MIN_JOINT_GAIN:
        return f"joint R² gain {gain:.3f} below {MIN_JOINT_GAIN}"
    retention = joint["s"] / baseline["s"]
    if retention < MIN_S_COEF_RETENTION:
        return f"surprise coefficient retention {retention:.2f} below {MIN_S_COEF_RETENTION}"
    return None


def summary_loses_signal(r2_full, r2_summary):
    """Fail if Gemini's summary R² keeps less than MIN_SUMMARY_RETENTION of the full R²."""
    retention = r2_summary / r2_full
    if retention < MIN_SUMMARY_RETENTION:
        return f"summary keeps {retention:.2f} of full-transcript R², below {MIN_SUMMARY_RETENTION}"
    return None


def compression_out_of_bounds(ratio):
    """Fail if the median transcript-to-summary length ratio is outside the bounds."""
    lo, hi = COMPRESSION_RATIO_BOUNDS
    if not lo <= ratio <= hi:
        return f"compression ratio {ratio:.1f} outside [{lo}, {hi}]"
    return None


def median_compression_ratio(lengths, model):
    """Median transcript-to-summary length ratio for one model, replication season only."""
    sub = lengths[
        (lengths["season"] == REPLICATION_SEASON) & (lengths["model"] == model)
    ]
    return (sub["transcript_words"] / sub["summary_words"]).median()


# ---------------------------------------------------------------------------
# Loaders for our results
# ---------------------------------------------------------------------------
def load_regression_results():
    """Load our Tables 2-3 regressions as {table: {spec: row dict}}, or skip if not built."""
    path = OUTPUT_DIR / "regression_results.parquet"
    if not path.exists():
        pytest.skip(f"{path.name} not built yet; run `doit` first")
    df = pd.read_parquet(path)
    df = df[df["table"].isin(TABLES)]
    return {t: g.set_index("spec").to_dict("index") for t, g in df.groupby("table")}


def load_summary_lengths():
    """Load per-(event, model) transcript and summary word counts, or skip if not built."""
    path = DATA_DIR / "summary_lengths.parquet"
    if not path.exists():
        pytest.skip(f"{path.name} not built yet; run `doit` first")
    return pd.read_parquet(path)


# ---------------------------------------------------------------------------
# CI: the paper's own numbers satisfy every criterion.
# This guards against a tolerance that no result could meet, or a transcription
# slip in paper_values.py that would make a criterion meaningless.
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("table,model", PAIRS)
def test_paper_satisfies_complementarity(table, model):
    t = TABLES[table]
    assert not_complementary(t["baseline"], t[model], t[f"{model}+s"]) is None


def test_paper_satisfies_summary_retention():
    assert (
        summary_loses_signal(pv.TABLE2["gemini"]["r2"], pv.TABLE3["gemini"]["r2"])
        is None
    )


def test_checks_reject_a_failing_case():
    # A joint regression that adds nothing over the surprise must be rejected,
    # otherwise the complementarity check could never fail.
    baseline = {"s": 0.22, "r2": 0.05}
    model = {"llm": 0.30, "r2": 0.02}
    joint = {"s": 0.22, "llm": 0.01, "r2": 0.052}
    assert not_complementary(baseline, model, joint) is not None
    assert r2_outside_paper_interval("2", "gemini", 0.20) is not None
    assert compression_out_of_bounds(5.0) is not None


def test_compression_ratio_ignores_the_update_season():
    # summary_lengths.parquet holds both seasons. Here the replication season
    # sits at the paper's 28x and the update at 5x, with more update events, so
    # a median pooled over both seasons would be 5x and fail the check.
    lengths = pd.DataFrame(
        {"season": ["2025Q4"] * 3 + ["2026Q4"] * 5,
         "event_id": range(8),
         "model": "gemini",
         "transcript_words": [2800] * 3 + [500] * 5,
         "summary_words": 100}
    )  # fmt: skip
    pooled = (lengths["transcript_words"] / lengths["summary_words"]).median()
    assert compression_out_of_bounds(pooled) is not None
    ratio = median_compression_ratio(lengths, "gemini")
    assert ratio == pytest.approx(28.0)
    assert compression_out_of_bounds(ratio) is None


# ---------------------------------------------------------------------------
# Our results against the paper (need pulled data; skipped in CI)
# ---------------------------------------------------------------------------
# Known replication misses on the frozen 2025Q4 logs. Each is recorded as an expected
# failure with the measured value, so the build runs while the tolerance stays as it was
# committed. The misses are reported in the report; no bound was changed.
KNOWN_MISSES = {
    ("compression", "gpt5nano"): "median ratio 13.02, below the bound of 14",
    ("r2", "2", "gpt5nano"): "R² 0.0332, below the paper's interval [0.04, 0.10]",
    ("r2", "3", "gemini+s"): "R² 0.1302, above the paper's interval [0.07, 0.13]",
}


def _expect_known_miss(key, value, strict=True):
    """A parameter that is expected to fail if `key` is a recorded miss."""
    if key not in KNOWN_MISSES:
        return value
    values = value if isinstance(value, tuple) else (value,)
    return pytest.param(
        *values, marks=pytest.mark.xfail(reason=KNOWN_MISSES[key], strict=strict)
    )


@pytest.mark.wrds
@pytest.mark.parametrize(
    "table,spec",
    # The Table 3 miss is by 0.0002, so a later CRSP revision could move it back inside.
    [
        _expect_known_miss(("r2", *cell), cell, strict=cell != ("3", "gemini+s"))
        for cell in CELLS
    ],
)
def test_r2_inside_paper_interval(table, spec):
    ours = load_regression_results()[table][spec]
    msg = r2_outside_paper_interval(table, spec, ours["r2"])
    assert msg is None, msg


@pytest.mark.wrds
@pytest.mark.parametrize("table,model", PAIRS)
def test_model_and_surprise_are_complementary(table, model):
    ours = load_regression_results()[table]
    msg = not_complementary(ours["baseline"], ours[model], ours[f"{model}+s"])
    assert msg is None, f"Table {table} {model}: {msg}"


@pytest.mark.wrds
def test_gemini_summaries_preserve_signal():
    ours = load_regression_results()
    msg = summary_loses_signal(ours["2"]["gemini"]["r2"], ours["3"]["gemini"]["r2"])
    assert msg is None, msg


@pytest.mark.wrds
@pytest.mark.parametrize(
    "model", [_expect_known_miss(("compression", m), m) for m in MODELS]
)
def test_summaries_about_28x_shorter(model):
    lengths = load_summary_lengths()
    in_sample = (lengths["season"] == REPLICATION_SEASON) & (lengths["model"] == model)
    if not in_sample.any():
        # The file exists as soon as `doit` runs, even with no prediction logs yet.
        # An empty sample has no median to test; the bounds apply once summaries exist.
        pytest.skip(f"no {REPLICATION_SEASON} summaries logged for {model} yet")
    ratio = median_compression_ratio(lengths, model)
    msg = compression_out_of_bounds(ratio)
    assert msg is None, f"{model}: {msg}"
