"""Extension tracker: R² on each return leg as a season's reporting weeks come in.

For each season and reporting week w, the sample is every event in weeks 1 to w. Returns
and signals are ranked within that sample, as a live tracker would rank the events it has
seen so far, and each signal's R² (with the paper's 99% bootstrap interval) is computed on
the close-to-close, overnight, intraday and 5-day drift returns. The signals are the
earnings surprise and every language-model system that has predictions for the season,
so the chart fills in by itself once the prediction logs are committed.

Writes DATA_DIR/extension_r2_by_week.parquet (the ChartBook dataframe) and
OUTPUT_DIR/extension_r2_by_week.html and .png (the site chart and the report figure).
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px

from settings import config

DATA_DIR = Path(config("DATA_DIR"))
OUTPUT_DIR = Path(config("OUTPUT_DIR"))
OUTPUT_FILE = DATA_DIR / "extension_r2_by_week.parquet"
MIN_EVENTS = 30  # a week with fewer events so far is left out
RETURNS = {  # the same four returns as extension_legs.py
    "close to close": "r_abn",
    "overnight": "r_abn_on",
    "intraday": "r_abn_id",
    "5-day drift": "drift_5d",
}


def load_signals(events, predictions=None):
    """Events with one column per available model's prediction, next to the surprise."""
    if predictions is None or predictions.empty:
        return events, []
    preds = predictions.sort_values("live").drop_duplicates(["event_id", "system"])
    wide = preds.pivot(index="event_id", columns="system", values="prediction")
    systems = sorted(wide.columns)
    return events.join(wide, on="event_id"), systems


def r2_by_week(events, predictions=None):
    """R² with its 99% interval for every season, week, return leg and signal."""
    from regression import fit_regression, percentile_rank

    data, systems = load_signals(events, predictions)
    rows = []
    for season, in_season in data.groupby("season"):
        for week in sorted(in_season["week"].unique()):
            so_far = in_season[in_season["week"] <= week].copy()
            for col in [*RETURNS.values(), "surprise_pct"]:
                so_far[col] = percentile_rank(so_far[col].astype(float))
            for signal in ["surprise_pct", *systems]:
                for name, col in RETURNS.items():
                    sample = so_far[[col, signal]].dropna()
                    if len(sample) < MIN_EVENTS:
                        continue
                    fit, ci = fit_regression(sample, col, [signal])
                    rows.append(
                        {"season": season, "week": int(week), "return": name,
                         "signal": signal, "n": int(fit.nobs), "r2": fit.rsquared,
                         "r2_lo": ci["r2"][0], "r2_hi": ci["r2"][1]}
                    )  # fmt: skip
    return pd.DataFrame(rows)


def plot_html(table, path):
    """Interactive lines for the site: one panel per season, one line per return leg."""
    fig = px.line(
        table,
        x="week",
        y="r2",
        color="return",
        line_dash="signal",
        facet_col="season",
        markers=True,
        error_y=table["r2_hi"] - table["r2"],
        error_y_minus=table["r2"] - table["r2_lo"],
        category_orders={"return": list(RETURNS)},
        labels={"week": "Reporting week (events so far)", "r2": "R²", "return": ""},
    )
    fig.update_xaxes(dtick=1)
    fig.write_html(path, include_plotlyjs="cdn")


def plot_png(table, path):
    """The same lines for the report, for the earnings surprise and each model."""
    seasons = sorted(table["season"].unique())
    fig, axes = plt.subplots(
        1, len(seasons), figsize=(11, 3.8), sharey=True, squeeze=False
    )
    for ax, season in zip(axes[0], seasons, strict=True):
        frame = table[table["season"] == season]
        for (signal, leg), grp in frame.groupby(["signal", "return"], sort=False):
            style = "-" if signal == "surprise_pct" else "--"
            ax.plot(grp["week"], grp["r2"], style, marker="o", label=f"{leg}, {signal}")
        ax.set_title(season)
        ax.set_xticks(sorted(frame["week"].unique()))
        ax.set_xlabel("Reporting week (events so far)")
    axes[0][0].set_ylabel("R²")
    handles, labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=4, fontsize=7, frameon=False)
    fig.tight_layout(rect=(0, 0.15, 1, 1))
    fig.savefig(path, dpi=200)
    plt.close(fig)


def main():
    """Build the table from cached data and write the dataframe and both figures."""
    events = pd.read_parquet(DATA_DIR / "clean_events.parquet")
    predictions_file = DATA_DIR / "predictions.parquet"
    predictions = (
        pd.read_parquet(predictions_file) if predictions_file.exists() else None
    )
    table = r2_by_week(events, predictions)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    table.to_parquet(OUTPUT_FILE, index=False)
    plot_html(table, OUTPUT_DIR / "extension_r2_by_week.html")
    plot_png(table, OUTPUT_DIR / "extension_r2_by_week.png")
    print(f"Wrote {len(table)} rows to {OUTPUT_FILE} and the figures to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
