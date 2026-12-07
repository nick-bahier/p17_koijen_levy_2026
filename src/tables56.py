"""Build the early/late and prompt optimization tables from frozen predictions."""

import pandas as pd

from regression import fit_regression, percentile_rank
from settings import config
from table56_checks import check_replication

LOSSES = ("mse", "mse_minus_cov")


def results_row(sample, system, surprise):
    """Fit one column and collect the statistics printed in the paper."""
    predictors = [system, "surprise"] if surprise else [system]
    fit, ci = fit_regression(sample, "return_rank", predictors)
    row = {
        "n": int(fit.nobs),
        "alpha": fit.params["const"],
        "alpha_se": fit.bse["const"],
        "llm": fit.params[system],
        "llm_se": fit.bse[system],
        "r2": fit.rsquared,
        "r2_lo": ci["r2"][0],
        "r2_hi": ci["r2"][1],
        "adj_r2": fit.rsquared_adj,
        "adj_lo": ci["adj_r2"][0],
        "adj_hi": ci["adj_r2"][1],
        "f": fit.fvalue,
    }
    if surprise:
        row.update(s=fit.params["surprise"], s_se=fit.bse["surprise"])
    return row


def ranked_sample(events, predictions, systems, season):
    """Rank the quarter first, then match complete predictions across systems."""
    quarter = (
        events.loc[events.season == season]
        .set_index("event_id", verify_integrity=True)
        .copy()
    )
    quarter["return_rank"] = percentile_rank(quarter.r_abn)
    quarter["surprise"] = percentile_rank(quarter.surprise_pct)
    scores = predictions.loc[
        (predictions.season == season)
        & ~predictions.live
        & predictions.system.isin(systems)
    ]
    wide = scores.pivot(index="event_id", columns="system", values="prediction")
    return quarter.join(wide[systems], how="inner").dropna(
        subset=["return_rank", "surprise", *systems]
    )


def table5(events, predictions, season="2025Q4"):
    """Compare the same events across both models within each half."""
    models = ["gemini", "gpt5nano"]
    data = ranked_sample(events, predictions, [m + "_summary" for m in models], season)
    rows = {
        (m, h): results_row(data[data.half == h], m + "_summary", True)
        for m in models
        for h in ("early", "late")
    }
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis(["model", "half"])


def table6(events, predictions, season="2025Q4"):
    """Compare the baseline and both frozen prompts on identical late events."""
    systems = {"baseline": "gemini_summary", **{k: "gemini_gepa_" + k for k in LOSSES}}
    data = ranked_sample(events, predictions, list(systems.values()), season)
    late = data[data.half == "late"]
    rows = {
        key + ("+s" if surprise else ""): results_row(late, system, surprise)
        for key, system in systems.items()
        for surprise in (False, True)
    }
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("spec")


def build(number, season="2025Q4"):
    """Write the requested table from cached data without calling a model."""
    data, output = config("DATA_DIR"), config("OUTPUT_DIR")
    if season != "2025Q4":
        output = output / season
    events = pd.read_parquet(data / "clean_events.parquet")
    predictions = pd.read_parquet(data / "predictions.parquet")
    if number == 6:
        folder = config("MANUAL_DATA_DIR") / "predictions" / season
        logs = [
            pd.read_csv(folder / f"gemini_gepa_{k}.csv").assign(
                season=season, live=False
            )
            for k in LOSSES
        ]
        result = table6(
            events, pd.concat([predictions, *logs], ignore_index=True), season
        )
    else:
        result = table5(events, predictions, season)
    output.mkdir(parents=True, exist_ok=True)
    result.to_csv(output / f"table{number}.csv")
    result.T.to_latex(
        output / f"table{number}.tex", float_format="%.3f", na_rep="", escape=True
    )
    if number == 6 and season == "2025Q4":
        checks = check_replication(
            pd.read_csv(output / "table5.csv", index_col=[0, 1]), result
        )
        pd.Series(checks, name="passed").to_csv(output / "table56_checks.csv")
