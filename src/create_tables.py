"""Produce Table 1, the data-validation tables and their LaTeX files.

Each table is written to OUTPUT_DIR as a LaTeX float whose caption states what the numbers
show; every number in a caption is computed here, never typed. Table 1 and the Compustat
reconciliation are only written once their inputs exist (prices, industries, Compustat EPS).
"""

from pathlib import Path

import numpy as np
import pandas as pd

import paper_values as pv
from clean_events import FUNNEL_FILE, SEASONS
from clean_events import OUTPUT_FILE as EVENTS_FILE
from pull_compustat_eps import OUTPUT_FILE as COMPUSTAT_FILE
from settings import config
from tolerances import EPS_MATCH_ABS_USD
from validation import eps_match_share, reconcile_eps

OUTPUT_DIR = Path(config("OUTPUT_DIR"))
SESSIONS = ["pre_open", "intraday", "post_close", "all"]
PANEL_C_COLUMNS = {
    "price": "price_pre",
    "r_abn": "r_abn",
    "coverage": "coverage",
    "dispersion": "dispersion",
    "surprise_pct": "surprise_pct",
}


def save_table(df, path, caption, label, index=True, float_format="%.2f"):
    """Write `df` as a LaTeX table float with a caption and label."""
    latex = df.to_latex(
        index=index,
        caption=caption,
        label=label,
        float_format=float_format,
        position="htbp",
        na_rep="",
    )
    Path(path).write_text(latex)


def build_funnel_table(funnel):
    """Event counts after each cleaning step, one column per season, in pipeline order."""
    steps = funnel["step"].unique()
    counts = funnel.groupby(["step", "season"])["n"].sum().unstack("season")
    counts = counts.reindex(steps).fillna(0).astype(int)
    return counts.rename_axis(index=None, columns=None)


def funnel_caption(table, season):
    """Caption for one season's funnel, with the start and end counts from the table."""
    start, end = int(table[season].iloc[0]), int(table[season].iloc[-1])
    removed = -table[season].diff()
    step, n_removed = removed.idxmax(), int(removed.max())
    return (
        f"Events remaining after each cleaning step, {season}. Of {start:,} I/B/E/S "
        f"announcements, {end:,} survive all steps. The largest drop is the step "
        f"'{step}', which removes {n_removed:,} events."
    )


def build_lag_table(events, season):
    """Transcript lag and readiness by call session for one season."""
    ev = events[events["season"] == season].copy()
    ev["within_24h"] = ev["transcript_lag_hours"] <= 24

    def summarize(frame):
        return frame.agg(
            calls=("event_id", "size"),
            median_h=("transcript_lag_hours", "median"),
            p90_h=("transcript_lag_hours", lambda s: s.quantile(0.9)),
            within_24h=("within_24h", "mean"),
            ready=("transcript_ready_before_open", "mean"),
        )

    by_session = summarize(ev.groupby("session"))
    overall = summarize(ev.assign(session="all").groupby("session"))
    table = pd.concat([by_session, overall]).reindex(SESSIONS)
    table.columns = [
        "Calls",
        "Median lag (h)",
        "90th pct (h)",
        "Within 24h",
        "Ready before open",
    ]
    return table.rename_axis(index=None)


def lag_caption(table, season):
    """Caption for the lag table: what the lag implies for acting before the open."""
    pre = table.loc["pre_open"]
    return (
        f"Hours between a call and its first Capital IQ transcript, and the share of calls "
        f"whose transcript existed before the next market open, {season}. Only "
        f"{pre['Ready before open'] * 100:.0f} percent of pre-open calls "
        f"({int(pre['Calls']):,} calls) have a transcript before that day's open, against "
        f"{table.loc['post_close', 'Ready before open'] * 100:.0f} percent of post-close calls."
    )


def build_eps_reconciliation(reconciled, n_events):
    """One-row summary of the I/B/E/S versus Compustat EPS comparison."""
    return pd.DataFrame(
        {
            "Events": [n_events],
            "Compared": [len(reconciled)],
            "Within tolerance": [eps_match_share(reconciled)],
            "Median abs. gap ($)": [reconciled["abs_diff"].median()],
        },
        index=["I/B/E/S vs Compustat"],
    )


def eps_caption(table, season):
    """Caption for the EPS reconciliation, with the match rate from the table."""
    row = table.iloc[0]
    return (
        f"I/B/E/S actual EPS against Compustat basic and diluted quarterly EPS, {season}. "
        f"{row['Within tolerance'] * 100:.0f} percent of the {int(row['Compared']):,} compared "
        f"events agree within ${EPS_MATCH_ABS_USD:.2f}; gaps can reflect street versus GAAP "
        f"definitions, so this bounds how far the surprise measure can be trusted."
    )


def percentile_rank(values):
    """Percentile rank (paper Eq. 8): rank / N within the season, ties averaged."""
    return values.rank(method="average") / values.notna().sum()


def _describe(values):
    """N, mean, SD, quartiles of a series, as in Table 1 Panels B and C."""
    return {
        "N": values.notna().sum(),
        "mean": values.mean(),
        "sd": values.std(),
        "p25": values.quantile(0.25),
        "median": values.median(),
        "p75": values.quantile(0.75),
    }


def compute_table1(events):
    """Compute the three panels of Table 1 for one season's events.

    Panel B's R2 regresses the percentile-ranked abnormal return on the percentile-ranked
    surprise, with ranks taken over the whole season (Eq. 8) and the regression run within
    each week. For one regressor, R2 is the squared correlation of the two rank series.
    """
    ev = events.copy()
    for col in ["r_abn", "surprise_pct", "price_pre", "coverage", "dispersion"]:
        ev[col] = ev[col].astype(float)
    ev["r_rank"] = percentile_rank(ev["r_abn"])
    ev["s_rank"] = percentile_rank(ev["surprise_pct"])

    panel_a = pd.crosstab(ev["week"], ev["ff12"]).reindex(
        index=range(1, 7), columns=pv.FF12_INDUSTRIES, fill_value=0
    )

    def week_row(frame):
        ranks = frame[["r_rank", "s_rank"]].dropna()
        r2 = ranks.corr().iloc[0, 1] ** 2 if len(ranks) >= 3 else np.nan
        return {
            "N": len(frame),
            "r_mean": frame["r_abn"].mean(),
            "r_med": frame["r_abn"].median(),
            "r_sd": frame["r_abn"].std(),
            "s_mean": frame["surprise_pct"].mean(),
            "s_med": frame["surprise_pct"].median(),
            "s_sd": frame["surprise_pct"].std(),
            "r2": r2,
        }

    rows = {week: week_row(ev[ev["week"] == week]) for week in range(1, 7)}
    rows["Total"] = week_row(ev)
    panel_b = pd.DataFrame(rows).T[pv.TABLE1_PANEL_B_COLUMNS].astype(float)

    panel_c = (
        pd.DataFrame(
            {name: _describe(ev[col]) for name, col in PANEL_C_COLUMNS.items()}
        )
        .T[pv.TABLE1_PANEL_C_COLUMNS]
        .astype(float)
    )

    return {
        "panel_a": panel_a,
        "panel_b": panel_b,
        "panel_c": panel_c,
        "n_early": int((ev["half"] == "early").sum()),
        "n_late": int((ev["half"] == "late").sum()),
    }


def write_table1(table1, season, output_dir=OUTPUT_DIR):
    """Write the three Table 1 panels for `season`, with captions comparing us to the paper."""
    n = int(table1["panel_a"].to_numpy().sum())
    diff = (n / pv.SAMPLE_SIZE - 1) * 100
    note = f"{n:,} events against the paper's {pv.SAMPLE_SIZE:,} ({diff:+.0f} percent)."
    panels = {
        "a": (
            "Events by reporting week and Fama-French 12 industry",
            table1["panel_a"],
            "%d",
        ),
        "b": (
            "Weekly return and surprise statistics (R2 on percentile ranks)",
            table1["panel_b"],
            "%.2f",
        ),
        "c": ("Descriptive statistics", table1["panel_c"], "%.2f"),
    }
    for key, (title, frame, fmt) in panels.items():
        if "N" in frame.columns:
            frame = frame.astype({"N": "int64"})
        save_table(
            frame,
            Path(output_dir) / f"table1_panel_{key}_{season}.tex",
            f"Table 1 Panel {key.upper()}, {season}: {title}. Sample: {note}",
            f"tab:table1_{key}_{season}",
            float_format=fmt,
        )


def main():
    """Write every table whose inputs exist."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    events = pd.read_parquet(EVENTS_FILE)
    funnel = pd.read_parquet(FUNNEL_FILE)
    funnel_table = build_funnel_table(funnel)
    compustat = pd.read_parquet(COMPUSTAT_FILE) if COMPUSTAT_FILE.exists() else None
    for season in SEASONS:
        save_table(
            funnel_table[[season]],
            OUTPUT_DIR / f"table_funnel_{season}.tex",
            funnel_caption(funnel_table, season),
            f"tab:funnel_{season}",
            float_format="%d",
        )
        lag = build_lag_table(events, season)
        save_table(
            lag,
            OUTPUT_DIR / f"table_lag_{season}.tex",
            lag_caption(lag, season),
            f"tab:lag_{season}",
        )
        season_events = events[events["season"] == season]
        if compustat is not None:
            eps = build_eps_reconciliation(
                reconcile_eps(season_events, compustat), len(season_events)
            )
            save_table(
                eps,
                OUTPUT_DIR / f"table_eps_reconciliation_{season}.tex",
                eps_caption(eps, season),
                f"tab:eps_{season}",
                float_format="%.2f",
            )
        if {"price_pre", "surprise_pct", "ff12", "r_abn"} <= set(events.columns):
            write_table1(compute_table1(season_events), season)
        else:
            print(
                f"Skipping Table 1 for {season}: prices, industries or returns not built yet"
            )
    print(f"Wrote tables to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
