"""Build Tables 2 and 3: returns on model predictions from full transcripts and summaries.

Table 2 uses each model's prediction from the full transcript, Table 3 its prediction
from its own summary. Each table has five columns, as in the paper without Opus:

    baseline     surprise alone
    gemini       Gemini prediction alone
    gpt5nano     GPT-5 nano prediction alone
    gemini+s     Gemini prediction and surprise
    gpt5nano+s   GPT-5 nano prediction and surprise

The abnormal return and the surprise are percentile ranks over the whole season (paper
Eq. 8). The model prediction enters as the model gave it, a return in percent, as in
Tables 5 and 6. Every column of both tables uses the same events: those with a return, a
surprise and a prediction from all four systems, so the baseline column is identical in
the two tables and columns differ only in the regressors.

Reads ``clean_events.parquet`` and ``predictions.parquet`` and makes no API calls.
Writes, to OUTPUT_DIR for the replication season and OUTPUT_DIR/<season> otherwise:

* ``regression_results.parquet``: one row per (table, spec), read by
  ``test_replication_tables23.py``
* ``table2.tex``, ``table3.tex``: the tables, with the paper's R² beside ours
"""

import pandas as pd

import paper_values as pv
from regression import fit_regression, percentile_rank
from settings import config

REPLICATION_SEASON = "2025Q4"
MODELS = {"gemini": "Gemini", "gpt5nano": "GPT-5 nano"}
INPUTS = {"2": "full", "3": "summary"}  # table number -> what the model read
PAPER = {"2": pv.TABLE2, "3": pv.TABLE3}
SYSTEMS = [f"{model}_{kind}" for kind in INPUTS.values() for model in MODELS]
SPECS = ["baseline", *MODELS, *(f"{model}+s" for model in MODELS)]
RESULTS_FILE = "regression_results.parquet"


def ranked_sample(events, predictions, season=REPLICATION_SEASON):
    """Rank the season first, then keep the events that all four systems scored."""
    quarter = (
        events.loc[events["season"] == season]
        .set_index("event_id", verify_integrity=True)
        .copy()
    )
    quarter["return_rank"] = percentile_rank(quarter["r_abn"])
    quarter["surprise"] = percentile_rank(quarter["surprise_pct"])
    scores = predictions.loc[
        (predictions["season"] == season)
        & ~predictions["live"].astype(bool)
        & predictions["system"].isin(SYSTEMS)
    ]
    wide = scores.pivot(index="event_id", columns="system", values="prediction")
    wide = wide.reindex(columns=SYSTEMS)
    return quarter.join(wide, how="inner").dropna(
        subset=["return_rank", "surprise", *SYSTEMS]
    )


def fit_spec(sample, table, spec):
    """Fit one column of one table and collect the statistics the paper prints."""
    model, _, with_surprise = spec.partition("+")
    system = None if spec == "baseline" else f"{model}_{INPUTS[table]}"
    predictors = [system] if system else []
    if spec == "baseline" or with_surprise:
        predictors.append("surprise")
    fit, ci = fit_regression(sample, "return_rank", predictors)
    row = {
        "table": table,
        "spec": spec,
        "n": int(fit.nobs),
        "alpha": fit.params["const"],
        "alpha_se": fit.bse["const"],
        "r2": fit.rsquared,
        "r2_lo": ci["r2"][0],
        "r2_hi": ci["r2"][1],
    }
    if "surprise" in predictors:
        row.update(s=fit.params["surprise"], s_se=fit.bse["surprise"])
    if system:
        row.update(llm=fit.params[system], llm_se=fit.bse[system])
    return row


def regression_results(events, predictions, season=REPLICATION_SEASON):
    """All columns of Tables 2 and 3, one row per (table, spec)."""
    sample = ranked_sample(events, predictions, season)
    rows = [fit_spec(sample, table, spec) for table in INPUTS for spec in SPECS]
    columns = ["table", "spec", "n", "alpha", "alpha_se", "s", "s_se", "llm", "llm_se",
               "r2", "r2_lo", "r2_hi"]  # fmt: skip
    return pd.DataFrame(rows, columns=columns)


# ---------------------------------------------------------------------------
# LaTeX
# ---------------------------------------------------------------------------
def _cell(value, pattern="{:.3f}"):
    return "" if pd.isna(value) else pattern.format(value)


def table_body(results, table):
    """The printed table: one column per spec, coefficients over standard errors."""
    fits = results[results["table"] == table].set_index("spec").loc[SPECS]
    lines = {}
    for label, col in [("Constant", "alpha"), ("Surprise", "s"), ("Model", "llm")]:
        lines[label] = [_cell(v) for v in fits[col]]
        lines[f"({label} s.e.)"] = [_cell(v, "({:.3f})") for v in fits[f"{col}_se"]]
    lines["$R^2$"] = [_cell(v) for v in fits["r2"]]
    lines["99\\% interval"] = [
        f"[{lo:.2f}, {hi:.2f}]" for lo, hi in zip(fits["r2_lo"], fits["r2_hi"])
    ]
    lines["$N$"] = [f"{n:,}" for n in fits["n"]]
    lines["Paper $R^2$"] = [_cell(PAPER[table][spec]["r2"]) for spec in SPECS]
    lines["Paper 99\\% interval"] = [
        "[{:.2f}, {:.2f}]".format(*PAPER[table][spec]["r2_ci"]) for spec in SPECS
    ]
    header = ["Surprise", *MODELS.values(), *(f"{m} + surprise" for m in MODELS.values())]  # fmt: skip
    body = pd.DataFrame.from_dict(lines, orient="index", columns=header)
    body.index = [i if not i.startswith("(") else "" for i in body.index]
    return body


def caption(results, table, season):
    """Caption with the sample size and the result computed from the regressions."""
    fits = results[results["table"] == table].set_index("spec")
    source = {
        "full": "the full transcript",
        "summary": "the model's own summary of the transcript",
    }[INPUTS[table]]
    best = max(MODELS, key=lambda m: fits.loc[f"{m}+s", "r2"])
    text = (
        f"The paper's Table {table}, {season}: ranked abnormal returns on the ranked earnings "
        f"surprise and each model's prediction from {source}, on the same "
        f"{int(fits['n'].iloc[0]):,} events in every column. Standard errors are in "
        f"parentheses and brackets hold 99 percent bootstrap intervals for $R^2$. The "
        f"surprise alone gives an $R^2$ of {fits.loc['baseline', 'r2']:.3f}; "
        + "; ".join(
            f"{name} alone gives {fits.loc[model, 'r2']:.3f}"
            for model, name in MODELS.items()
        )
        + f". Adding {MODELS[best]} to the surprise gives "
        f"{fits.loc[best + '+s', 'r2']:.3f}."
    )
    if season == REPLICATION_SEASON:
        text += (
            " The last two rows repeat the paper's values, which use Gemini 2.5 "
            "Flash-Lite where we use Gemini 3.1 Flash-Lite."
        )
    else:
        text += (
            " The last two rows repeat the paper's values for its 2025 sample, for "
            "reference."
        )
    return text


def write_table(results, table, season, output):
    """Write one table as a LaTeX float."""
    latex = table_body(results, table).to_latex(
        caption=caption(results, table, season),
        label=f"tab:table{table}_{season}",
        position="htbp",
        escape=False,
        column_format="l" + "c" * len(SPECS),
    )
    (output / f"table{table}.tex").write_text(latex)


def output_dir(season=REPLICATION_SEASON):
    """Replication results go to OUTPUT_DIR, another season to its own subfolder."""
    output = config("OUTPUT_DIR")
    return output if season == REPLICATION_SEASON else output / season


def build(season=REPLICATION_SEASON):
    """Write the regression results and both tables from cached data."""
    data = config("DATA_DIR")
    events = pd.read_parquet(data / "clean_events.parquet")
    predictions = pd.read_parquet(data / "predictions.parquet")
    results = regression_results(events, predictions, season)
    output = output_dir(season)
    output.mkdir(parents=True, exist_ok=True)
    results.to_parquet(output / RESULTS_FILE, index=False)
    for table in INPUTS:
        write_table(results, table, season, output)
    return results


if __name__ == "__main__":
    import sys

    print(build(*sys.argv[1:2]).to_string(index=False))
