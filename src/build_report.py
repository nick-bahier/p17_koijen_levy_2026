"""Build the report from the project's local tables and figures."""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import pandas as pd

from paper_values import SAMPLE_SIZE, TABLE1_PANEL_C
from settings import config


def exhibits(output):
    """Find report tables and figures for the replication and the update."""
    return sorted(
        path
        for folder in (output, output / "2026Q3")
        for pattern in ("table*.tex", "sentiment*.tex", "extension_legs*.tex", "*.png")
        for path in folder.glob(pattern)
    )


def input_times():
    """Track cached outputs without starting another data pull to build the report."""
    output, data = config("OUTPUT_DIR"), config("DATA_DIR")
    paths = exhibits(output) + [data / "clean_events.parquet", data / "lm_scores.parquet",
                               output / "sentiment_baseline.csv", output / "table6.csv",
                               output / "table1_scorecard_cells_2025Q4.csv"]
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
                "table5": "Compare early and late calls using each model's own summaries.",
                "table6": "Compare the baseline and optimized prompts on the same late calls.",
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
        (folder / "findings.tex").write_text(findings(output))
        (folder / "exhibits.tex").write_text("\n".join(exhibit_text(path) for path in exhibits(output)))
        subprocess.run(["latexmk", "-pdf", "-halt-on-error", "-interaction=nonstopmode",
                        f"-outdir={tmp}", str(source)], check=True,
                       env={**os.environ, "TEXINPUTS": tmp + os.pathsep + os.environ.get("TEXINPUTS", "")})
        shutil.copyfile(folder / "report.pdf", output / "report.pdf")
    return {"inputs": input_times()}
