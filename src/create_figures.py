"""Produce the figures for the report (PNG) and the ChartBook site (HTML).

Currently: coverage through time, the data-validation figure showing how many announcements
survive each linking step week by week, so any break in coverage is visible.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px

from clean_events import FUNNEL_FILE, SEASONS
from settings import config

OUTPUT_DIR = Path(config("OUTPUT_DIR"))
COVERAGE_STEPS = [
    "I/B/E/S announcements in a season window",
    "with a consensus before the announcement",
    "linked to a CRSP permno",
    "matched to a Capital IQ earnings call",
]


def coverage_by_week(funnel):
    """Announcements per calendar week at each linking step, in long form."""
    steps = funnel[funnel["step"].isin(COVERAGE_STEPS)]
    out = steps.groupby(["season", "step", "week_of"], as_index=False)["n"].sum()
    out["step"] = pd.Categorical(out["step"], COVERAGE_STEPS, ordered=True)
    return out.sort_values(["season", "step", "week_of"])


def plot_coverage_png(coverage, path):
    """Save the weekly coverage lines, one panel per season, as a PNG for the report."""
    seasons = list(SEASONS)
    fig, axes = plt.subplots(1, len(seasons), figsize=(11, 3.8), sharey=True)
    for ax, season in zip(axes, seasons, strict=True):
        frame = coverage[coverage["season"] == season]
        for step, grp in frame.groupby("step", observed=True):
            ax.plot(grp["week_of"], grp["n"], marker="o", label=step)
        ax.set_title(season)
        ax.set_xlabel("Week of announcement")
        ax.tick_params(axis="x", rotation=45)
    axes[0].set_ylabel("Announcements per week")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=2, fontsize=8, frameon=False)
    fig.tight_layout(rect=(0, 0.12, 1, 1))
    fig.savefig(path, dpi=200)
    plt.close(fig)


def plot_coverage_html(coverage, path):
    """Save the same coverage lines as an interactive HTML chart for the ChartBook site."""
    fig = px.line(
        coverage.assign(step=coverage["step"].astype(str)),
        x="week_of",
        y="n",
        color="step",
        facet_col="season",
        markers=True,
        labels={
            "week_of": "Week of announcement",
            "n": "Announcements per week",
            "step": "",
        },
    )
    fig.write_html(path)


def main():
    """Write the coverage figure in both formats."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    coverage = coverage_by_week(pd.read_parquet(FUNNEL_FILE))
    plot_coverage_png(coverage, OUTPUT_DIR / "coverage_by_week.png")
    plot_coverage_html(coverage, OUTPUT_DIR / "coverage_by_week.html")
    print(f"Wrote coverage figures to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
