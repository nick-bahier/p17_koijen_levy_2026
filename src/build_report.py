"""Build the report from the project's local tables and figures."""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import pandas as pd

from paper_values import (SAMPLE_SIZE, SUMMARY_COMPRESSION_RATIO, TABLE1_PANEL_C, TABLE2, TABLE3,
                          TABLE6)
from settings import config


def exhibits(output):
    """Find report tables and figures for the replication and the update."""
    # The replication's exhibits come first, then the update's, each in name order.
    return [
        path
        for folder in (output, output / "2026Q3")
        for path in sorted(
            path
            for pattern in ("table*.tex", "sentiment*.tex", "extension_legs*.tex", "*.png")
            for path in folder.glob(pattern)
        )
    ]


def input_times():
    """Track cached outputs without starting another data pull to build the report."""
    output, data = config("OUTPUT_DIR"), config("DATA_DIR")
    paths = exhibits(output) + [data / "clean_events.parquet", data / "lm_scores.parquet",
                               output / "sentiment_baseline.csv", output / "table6.csv",
                               output / "table5.csv", output / "2026Q3" / "table5.csv",
                               output / "2026Q3" / "table6.csv",
                               output / "table1_scorecard_cells_2025Q4.csv",
                               output / "regression_results.parquet",
                               output / "2026Q3" / "regression_results.parquet",
                               output / "extension_legs_table2_2025Q4.csv",
                               data / "predictions.parquet", data / "summary_lengths.parquet",
                               data / "ciq_transcripts.parquet"]
    return {str(path): path.stat().st_mtime_ns for path in paths if path.is_file()}


def sample_summary(events_file, scores_file):
    """Describe the measured samples and sentiment coverage."""
    if not events_file.exists():
        return "The replication covers 2025Q4. The update covers July and August 2026."
    events = pd.read_parquet(events_file)
    base = events.loc[events.season == "2025Q4"]
    update = events.loc[events.season == "2026Q3"]
    lines = [
        f"Our replication contains {len(base):,} events in 2025Q4. The paper has {SAMPLE_SIZE:,}. "
        f"The median share price is \\${base.price_pre.median():.2f} in our sample and "
        f"\\${TABLE1_PANEL_C['price'][4]:.2f} in the paper. "
        f"The update contains {len(update):,} events in July and August 2026, "
        "the latest period with both consensus forecasts and transcripts."
    ]
    if scores_file.exists():
        scores = pd.read_parquet(scores_file)
        matched = base[["event_id"]].merge(scores, validate="one_to_one")
        lines.append(
            f"Of the replication calls, {matched.full.notna().sum():,} have a full-call tone score "
            f"and {matched.qa.notna().sum():,} have a Q\\&A tone score. A score requires "
            "at least one positive or negative dictionary word."
        )
    return "\n\n".join(lines)


def findings(output):
    """Summarize available results without substituting estimates for missing model runs."""
    lines = []
    card = output / "table1_scorecard_cells_2025Q4.csv"
    if card.exists():
        cells = pd.read_csv(card)
        lines.append(f"Table 1 reproduces {cells['Within tolerance'].sum()} of {len(cells)} cells "
                     "within the precommitted tolerances. Coverage differs across the two samples.")
    baseline = output / "sentiment_baseline.csv"
    if baseline.exists():
        fits = pd.read_csv(baseline).set_index(["return", "signals"])
        surprise = fits.loc[("r_abn", "surprise_pct")]
        joint = fits.loc[("r_abn", "full + surprise_pct")]
        overnight = fits.loc[("r_abn_on", "full + surprise_pct")]
        intraday = fits.loc[("r_abn_id", "full + surprise_pct")]
        lines.append(f"On {int(joint.n):,} matched calls, the earnings surprise alone explains "
                     f"{100*surprise.r2:.2f} percent of variation in ranked daily returns. "
                     f"Adding full-call tone raises that figure to {100*joint.r2:.2f} percent. "
                     f"Together they explain {100*overnight.r2:.2f} percent overnight and "
                     f"{100*intraday.r2:.2f} percent during the trading day. "
                     "These regressions describe the price reaction. Some transcripts became "
                     "available only after the price had moved.")
    if not (output / "table6.csv").exists():
        lines.append("The optimized-prompt results are pending the frozen predictions. "
                     "The dictionary results alone cannot establish whether prompt optimization helps.")
    return "\n\n".join(lines)


MODEL_NAMES = {"gemini": "Gemini 3.1 Flash-Lite", "gpt5nano": "GPT-5 nano"}


def _pct(value):
    return f"{100 * value:.1f}"


def regression_text(results, season):
    """Tables 2 and 3 in words, for one season."""
    fits = results.set_index(["table", "spec"])
    base = fits.loc[("2", "baseline")]
    parts = [f"In {season}, on {int(base.n):,} events scored by all four systems, the earnings "
             f"surprise alone explains {_pct(base.r2)} percent of the variation in ranked returns."]
    for table, source in (("2", "the full transcript"), ("3", "its own summary")):
        cells = fits.loc[table]
        alone = " and ".join(f"{_pct(cells.loc[m, 'r2'])} percent for {name}"
                             for m, name in MODEL_NAMES.items())
        joint = " and ".join(f"{_pct(cells.loc[m + '+s', 'r2'])} percent"
                             for m in MODEL_NAMES)
        parts.append(f"A prediction from {source} alone explains {alone}; with the surprise "
                     f"added, {joint}.")
    return " ".join(parts)


def paper_comparison(results):
    """Count the R-squared cells inside the paper's 99 percent intervals and name the rest."""
    paper = {"2": TABLE2, "3": TABLE3}
    outside = []
    for row in results.itertuples():
        lo, hi = paper[row.table][row.spec]["r2_ci"]
        if not lo <= row.r2 <= hi:
            model, _, joint = row.spec.partition("+")
            name = MODEL_NAMES.get(model, "surprise alone") + (" with surprise" if joint else "")
            outside.append(f"Table {row.table} {name} "
                           f"({row.r2:.4f} against [{lo:.2f}, {hi:.2f}])")
    text = (f"Of the {len(results)} $R^2$ values in Tables 2 and 3, {len(results) - len(outside)} "
            "lie inside the paper's 99 percent bootstrap interval for the same cell.")
    if outside:
        text += " Outside it: " + "; ".join(outside) + "."
    return text


def joint_gain(results, model):
    """How far model plus surprise beats the better single signal (Table 2)."""
    fits = results.set_index(["table", "spec"])["r2"]
    return fits["2", model + "+s"] - max(fits["2", "baseline"], fits["2", model])


def update_text(base, update):
    """Say whether the complementarity result held in the update season."""
    lines = []
    for m, name in MODEL_NAMES.items():
        before, after = joint_gain(base, m), joint_gain(update, m)
        held = "held up" if after >= 0.01 else "did not hold up"
        lines.append(f"For {name}, adding the full-transcript prediction to the surprise raised "
                     f"$R^2$ by {_pct(before)} percentage points over the better single signal "
                     f"in 2025Q4 and by {_pct(after)} in 2026Q3, so the result {held}.")
    return " ".join(lines)


def cost_and_length_text(predictions, lengths, season="2025Q4"):
    """What the season cost and how much shorter the summaries are."""
    predictions = predictions[(predictions.season == season) & ~predictions.live]
    lengths = lengths[(lengths.season == season) & ~lengths.live]
    if predictions.empty or lengths.empty:
        return ""
    cost = {m: predictions.loc[predictions.system.str.startswith(m), "cost_usd"].sum()
            + lengths.loc[lengths.model == m, "cost_usd"].sum() for m in MODEL_NAMES}
    ratio = {m: (g.transcript_words / g.summary_words).median() for m, g in lengths.groupby("model")}
    lo, hi = SUMMARY_COMPRESSION_RATIO / 2, SUMMARY_COMPRESSION_RATIO * 2
    events = predictions.event_id.nunique()
    text = (f"Running both models on full transcripts and on summaries for {events:,} events in "
            f"{season} cost \\${sum(cost.values()):.2f} at list prices: "
            + " and ".join(f"\\${cost[m]:.2f} for {name}" for m, name in MODEL_NAMES.items())
            + f". The paper reports under \\$10 for Gemini on {SAMPLE_SIZE:,} events. ")
    text += ("The median transcript is "
             + " and ".join(f"{ratio[m]:.1f} times as long as its {name} summary"
                            for m, name in MODEL_NAMES.items() if m in ratio)
             + f". The paper reports about {SUMMARY_COMPRESSION_RATIO} for Opus summaries, and "
             f"before running the models we set a tolerance of {lo:.0f} to {hi:.0f}.")
    failed = [name for m, name in MODEL_NAMES.items() if m in ratio and not lo <= ratio[m] <= hi]
    if failed:
        text += (f" {' and '.join(failed)} falls outside that range. We report this as a "
                 "difference from the paper and have not changed the tolerance.")
    return text


def version_text(events, transcripts):
    """Which Capital IQ transcript version the models read, by season."""
    merged = events[["event_id", "season"]].merge(transcripts, on="event_id")
    parts = []
    for season, group in merged.groupby("season"):
        shares = group.transcript_version.value_counts(normalize=True)
        parts.append(f"in {season}, " + ", ".join(f"{100 * share:.0f} percent {name}"
                                                    for name, share in shares.items()))
    return ("The models read the earliest version of each transcript, the one closest to what "
            "a reader had on the day: " + "; ".join(parts) + ".")


PROMPT_NAMES = {"mse": "squared error", "mse_minus_cov": "squared error less covariance"}


def early_late_text(table5, season):
    """Table 5 in words: each model's joint R² on early and on late calls."""
    parts, rises = [], []
    for model, name in MODEL_NAMES.items():
        early, late = table5.loc[(model, "early"), "r2"], table5.loc[(model, "late"), "r2"]
        rises.append(late > early)
        parts.append(f"{_pct(early)} percent on early calls and {_pct(late)} on late calls "
                     f"for {name}")
    text = (f"Splitting {season} into early and late calls (Table 5), the summary prediction "
            f"and the surprise together explain {'; '.join(parts)}.")
    if season == "2025Q4":
        verdict = ("as for both models here" if all(rises) else
                   "which neither model shows here" if not any(rises) else
                   "which holds here for " + " and ".join(
                       name for name, up in zip(MODEL_NAMES.values(), rises) if up)
                   + " but not for " + " and ".join(
                       name for name, up in zip(MODEL_NAMES.values(), rises) if not up))
        text += (" In the paper every model explains more on late calls than on early ones, "
                 + verdict + ".")
    return text


def optimization_text(table6, season):
    """Table 6 in words: the baseline prompt against the two optimized prompts."""
    r2 = table6["r2"]
    alone = ", ".join(f"{_pct(r2[k])} percent with the prompt optimized for {name}"
                      for k, name in PROMPT_NAMES.items())
    joint = " and ".join(_pct(r2[k + "+s"]) for k in PROMPT_NAMES)
    wins = [r2[k + s] > r2["baseline" + s] for k in PROMPT_NAMES for s in ("", "+s")]
    verdict = ("Both optimized prompts beat the baseline, alone and with the surprise."
               if all(wins) else
               "Neither optimized prompt beats the baseline, alone or with the surprise."
               if not any(wins) else
               f"The optimized prompts beat the baseline in {sum(wins)} of {len(wins)} "
               "comparisons.")
    if season == "2025Q4":
        opening = (f"On the {int(table6['n'].iloc[0]):,} late calls of 2025Q4 (Table 6), "
                   "Gemini's summary prediction")
    else:
        opening = (f"Applied unchanged to the {int(table6['n'].iloc[0]):,} late calls of "
                   f"{season}, the same prompts give a summary prediction that")
    text = (f"{opening} explains {_pct(r2['baseline'])} percent of the variation in ranked "
            f"returns with the baseline prompt, {alone}. With the surprise added the figures "
            f"are {_pct(r2['baseline+s'])}, {joint} percent. {verdict}")
    lo, hi = table6.loc["baseline", ["r2_lo", "r2_hi"]]
    if all(lo <= r2[k] <= hi for k in PROMPT_NAMES):
        text += (" Each optimized value lies inside the baseline's 99 percent bootstrap "
                 f"interval of {_pct(lo)} to {_pct(hi)}, so the differences are small "
                 "relative to sampling error.")
    if season == "2025Q4":
        inside = sum(v["r2_ci"][0] <= r2[k] <= v["r2_ci"][1] for k, v in TABLE6.items())
        paper = " and ".join(_pct(TABLE6[k]["r2"]) for k in PROMPT_NAMES)
        text += (f" The paper reports a gain from optimization, from "
                 f"{_pct(TABLE6['baseline']['r2'])} percent to {paper}"
                 + (", which we do not reproduce" if not all(wins) else "")
                 + f"; {inside} of our {len(TABLE6)} values lie inside its 99 percent "
                 "intervals. The optimized prompts were trained on early 2025Q4 calls only "
                 "and frozen before any late call was scored.")
    return text


def extension_text(legs):
    """The extension in words: where each system's R² sits once the return is split in legs."""
    fits = legs[legs.half == "all"].set_index(["calls", "return", "signals"])
    if ("all calls", "overnight", "surprise_pct") not in fits.index:
        return ""

    def r2(calls, leg, signals):
        return fits.loc[(calls, leg, signals), "r2"]

    n = int(fits.loc[("all calls", "overnight", "surprise_pct"), "n"])
    models = "; ".join(
        f"{_pct(r2('all calls', 'overnight', m + '_full'))} percent overnight and "
        f"{_pct(r2('all calls', 'intraday', m + '_full'))} intraday for {name}, "
        f"{_pct(r2('all calls', 'overnight', m + '_full + surprise_pct'))} and "
        f"{_pct(r2('all calls', 'intraday', m + '_full + surprise_pct'))} with the surprise"
        for m, name in MODEL_NAMES.items())
    text = (f"Splitting the 2025Q4 return into legs (the extension), on the same {n:,} calls "
            f"the full-transcript prediction explains {models}. The surprise alone explains "
            f"{_pct(r2('all calls', 'overnight', 'surprise_pct'))} percent overnight and "
            f"{_pct(r2('all calls', 'intraday', 'surprise_pct'))} intraday. What the models "
            "explain is therefore priced by the open, so a reader who can trade only after the "
            "open gains little from it.")
    during = ("during trading hours", "intraday", "gemini_full")
    if during in fits.index:
        row = fits.loc[during]
        text += (f" For the {int(row.n):,} calls held during trading hours, when the open comes "
                 f"before the call, {MODEL_NAMES['gemini']} explains {_pct(row.r2)} percent of the "
                 f"intraday return, with a 99 percent interval of {_pct(row.r2_lo)} to "
                 f"{_pct(row.r2_hi)}.")
    drift = fits.xs(("all calls", "5-day drift"), level=["calls", "return"])["r2"]
    text += (f" No system explains more than {_pct(drift.max())} percent of the drift over the "
             "five trading days after the event day.")
    return text


def extension_findings(output):
    """The extension's main table in words, when the pipeline has built it."""
    path = output / "extension_legs_table2_2025Q4.csv"
    return extension_text(pd.read_csv(path)) if path.exists() else ""


def split_findings(output):
    """Part 4 results in words: Tables 5 and 6 for the replication and the update."""
    lines = []
    for season, folder in (("2025Q4", output), ("2026Q3", output / "2026Q3")):
        parts = []
        if (folder / "table5.csv").exists():
            parts.append(early_late_text(
                pd.read_csv(folder / "table5.csv", index_col=[0, 1]), season))
        if (folder / "table6.csv").exists():
            parts.append(optimization_text(
                pd.read_csv(folder / "table6.csv", index_col=0), season))
        if parts:
            lines.append(" ".join(parts))
    return "\n\n".join(lines)


def model_findings(output, data):
    """Part 3 results: Tables 2 and 3, the update, cost, summary length and versions."""
    lines = []
    results = output / "regression_results.parquet"
    update = output / "2026Q3" / "regression_results.parquet"
    if results.exists():
        base = pd.read_parquet(results)
        lines.append(regression_text(base, "2025Q4") + " " + paper_comparison(base))
        if update.exists():
            later = pd.read_parquet(update)
            lines.append(regression_text(later, "2026Q3") + " " + update_text(base, later))
    scores, lengths = data / "predictions.parquet", data / "summary_lengths.parquet"
    if scores.exists() and lengths.exists():
        text = cost_and_length_text(pd.read_parquet(scores), pd.read_parquet(lengths))
        if text:
            lines.append(text)
    events, text = data / "clean_events.parquet", data / "ciq_transcripts.parquet"
    if events.exists() and text.exists():
        lines.append(version_text(pd.read_parquet(events), pd.read_parquet(
            text, columns=["event_id", "transcript_version"])))
    return "\n\n".join(lines)


def exhibit_text(path):
    """Keep the source caption and fit each exhibit to the page."""
    name = path.stem
    if path.suffix == ".png":
        caption = {
            "coverage_by_week": "Weekly event counts show where the sample narrows as filters are applied.",
            "extension_r2_by_week": "Cumulative explanatory power of the earnings surprise and each available model on each return leg, using all events through each reporting week.",
        }.get(name, name.replace("_", " ").capitalize())
        return (r"\begin{figure}[htbp]\centering\includegraphics[width=\linewidth,height=.75\textheight,keepaspectratio]{"
                + path.resolve().as_posix() + r"}\caption{" + caption + r"}\end{figure}")
    text = path.read_text()
    if r"\begin{table}" not in text:
        season = "2026Q3" if path.parent.name == "2026Q3" else "2025Q4"
        if name == "sentiment_baseline":
            count = int(pd.read_csv(path.with_suffix(".csv"), usecols=["n"]).iloc[0, 0])
            caption = (f"2025Q4. All regressions use the same {count:,} calls with tone scores for "
                       "the full call, prepared remarks and Q\\&A. Each return has its own regression. "
                       "Intervals are 99 percent bootstrap intervals.")
        elif name.startswith("sentiment_"):
            caption = f"{season}, Table {name[-1]} sample. Compare call tone, earnings surprise and model predictions on events with tone scores for all three sections. The table gives the matched sample size."
        else:
            caption = {
                "table5": ("Early against late calls, each model reading its own summaries. "
                           "A model whose edge came from what it already knew would explain "
                           "less on late calls; the results paragraph says whether ours do."),
                "table6": ("The baseline prompt against the two prompts optimized on early "
                           "calls, scored on the same late calls. Where the intervals overlap, "
                           "the prompts cannot be told apart at this sample size."),
            }.get(name, name.replace("_", " ").capitalize())
            caption = f"{season}. {caption}"
        text = r"\begin{table}[htbp]\centering\caption{" + caption + "}\n" + text + r"\end{table}"
    return text.replace(r"\begin{tabular}", r"\begin{adjustbox}{max totalsize={\linewidth}{.76\textheight}}\begin{tabular}").replace(
        r"\end{tabular}", r"\end{tabular}\end{adjustbox}"
    )


def build():
    """Compile the current exhibits and replace the PDF after a successful build."""
    output, data = config("OUTPUT_DIR"), config("DATA_DIR")
    output.mkdir(parents=True, exist_ok=True)
    source = Path("reports/report.tex").resolve()
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "sample.tex").write_text(sample_summary(data / "clean_events.parquet", data / "lm_scores.parquet"))
        (folder / "findings.tex").write_text(
            "\n\n".join(t for t in (findings(output), model_findings(output, data),
                                    split_findings(output), extension_findings(output)) if t))
        (folder / "exhibits.tex").write_text("\n".join(exhibit_text(path) for path in exhibits(output)))
        subprocess.run(["latexmk", "-pdf", "-halt-on-error", "-interaction=nonstopmode",
                        f"-outdir={tmp}", str(source)], check=True,
                       env={**os.environ, "TEXINPUTS": tmp + os.pathsep + os.environ.get("TEXINPUTS", "")})
        shutil.copyfile(folder / "report.pdf", output / "report.pdf")
    return {"inputs": input_times()}
