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
from pull_crsp_daily import STOCK_FILE as CRSP_FILE
from settings import WINSOR_LIMITS, config
from tolerances import (
    EPS_MATCH_ABS_USD,
    MIN_WEEK_N_FOR_STATS,
    count_within,
    r2_within,
    stat_within,
)
from validation import eps_match_share, events_with_later_split, reconcile_eps

OUTPUT_DIR = Path(config("OUTPUT_DIR"))
SESSIONS = ["pre_open", "intraday", "post_close", "all"]
REPLICATION_SEASON = "2025Q4"  # the season the paper's Table 1 covers
PANEL_C_COLUMNS = {
    "price": "price_pre",
    "r_abn": "r_abn",
    "coverage": "coverage",
    "dispersion": "dispersion",
    "surprise_pct": "surprise_pct",
}


def _escape_dollar(text):
    """Escape a dollar sign so LaTeX prints it instead of starting math mode."""
    return text.replace("$", r"\$") if isinstance(text, str) else text


def save_table(df, path, caption, label, index=True, float_format="%.2f"):
    """Write `df` as a LaTeX table float with a caption and label.

    Dollar signs in the caption and in row and column labels are escaped.
    """
    df = df.rename(index=_escape_dollar, columns=_escape_dollar)
    latex = df.to_latex(
        index=index,
        caption=_escape_dollar(caption),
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
        """Aggregate lag statistics for one grouping of calls."""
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


PRICE_FLOOR_USD = (
    5.0  # low-priced firms: a one-cent EPS miss is a large percent of price
)


def build_split_check(events, flagged):
    """Surprise SD for all events, without later splits, and for prices of at least $5.

    The last row is not a split check: it shows that the price composition of the sample,
    not splits, drives the gap to the paper's surprise SD. It uses all events.
    """
    surprise = events["surprise_pct"].astype(float)
    priced = events["price_pre"].astype(float) >= PRICE_FLOOR_USD
    return pd.DataFrame(
        {
            "Events": [len(events), int((~flagged).sum()), int(priced.sum())],
            "Surprise SD": [
                surprise.std(),
                surprise[~flagged].std(),
                surprise[priced].std(),
            ],
        },
        index=[
            "All events",
            "No later split",
            f"Price at least ${PRICE_FLOOR_USD:.0f}",
        ],
    )


def split_caption(table, flagged, season):
    """Caption for the split check, with the counts and the two SDs from the table."""
    n_flagged = int(flagged.sum())
    return (
        f"Surprise SD with and without events whose CRSP price adjustment factor changed "
        f"after the event, {season}. {n_flagged:,} of {len(flagged):,} events "
        f"({n_flagged / len(flagged) * 100:.1f} percent) changed before the end of the CRSP "
        f"data; dropping them moves the SD from {table.loc['All events', 'Surprise SD']:.2f} "
        f"to {table.loc['No later split', 'Surprise SD']:.2f}. Splits after the end of the "
        f"CRSP data are not seen, so this is a lower bound. Keeping only events priced at "
        f"least ${PRICE_FLOOR_USD:.0f} instead moves it to {table.iloc[2]['Surprise SD']:.2f}, "
        f"so the sample's low-priced firms, not splits, drive the gap."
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


def clip_to_quantiles(values, limits=WINSOR_LIMITS):
    """Winsorize a series: clip it at its lower and upper quantile (Table 1 caption)."""
    low, high = values.quantile(limits[0]), values.quantile(limits[1])
    return values.clip(lower=low, upper=high)


def compute_table1(events):
    """Compute the three panels of Table 1 for one season's events.

    Panel B's R2 regresses the percentile-ranked abnormal return on the percentile-ranked
    surprise, with ranks taken over the whole season (Eq. 8) and the regression run within
    each week. For one regressor, R2 is the squared correlation of the two rank series.
    The abnormal return arrives raw from event_returns, so it is ranked raw and winsorized
    only for the descriptive statistics, as in the paper's Table 1.
    """
    ev = events.copy()
    for col in ["r_abn", "surprise_pct", "price_pre", "coverage", "dispersion"]:
        ev[col] = ev[col].astype(float)
    ev["r_rank"] = percentile_rank(ev["r_abn"])
    ev["s_rank"] = percentile_rank(ev["surprise_pct"])
    ev["r_abn"] = clip_to_quantiles(ev["r_abn"])

    panel_a = pd.crosstab(ev["week"], ev["ff12"]).reindex(
        index=range(1, 7), columns=pv.FF12_INDUSTRIES, fill_value=0
    )

    def week_row(frame):
        """Panel B statistics and R2 for one set of events."""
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


SCORECARD_GROUPS = [
    "Event counts",
    "Surprise statistics",
    "Price statistics",
    "Return statistics",
    "Coverage and dispersion",
    "R2 on percentile ranks",
]


def scorecard_group(row, statistic):
    """Which family of Table 1 statistics a cell belongs to."""
    if statistic == "N":
        return "Event counts"
    if statistic == "r2":
        return "R2 on percentile ranks"
    if statistic.startswith("s_") or row == "surprise_pct":
        return "Surprise statistics"
    if row == "price":
        return "Price statistics"
    if row in ("coverage", "dispersion"):
        return "Coverage and dispersion"
    return "Return statistics"


def table1_scorecard(table1):
    """List every Table 1 cell compared with the paper and whether it is within tolerance.

    Uses the tolerances committed before any of our results (tolerances.py). Weekly
    statistics are compared only for weeks where the paper has enough events.
    """
    cells = []

    def add(panel, row, statistic, ours, paper, within_tolerance):
        """Append one compared cell to the scorecard."""
        group = scorecard_group(str(row), statistic)
        cells.append(
            (
                panel,
                str(row),
                statistic,
                group,
                float(ours),
                float(paper),
                bool(within_tolerance),
            )
        )

    panel_a = table1["panel_a"]
    total = int(panel_a.to_numpy().sum())
    add("A", "Total", "N", total, pv.SAMPLE_SIZE, count_within(total, pv.SAMPLE_SIZE))
    for week, paper_n in pv.TABLE1_PANEL_A_WEEK_TOTALS.items():
        ours = int(panel_a.loc[week].sum())
        add("A", f"Week {week}", "N", ours, paper_n, count_within(ours, paper_n))
    for industry, paper_n in zip(pv.FF12_INDUSTRIES, pv.TABLE1_PANEL_A_INDUSTRY_TOTALS):
        ours = int(panel_a[industry].sum())
        add("A", industry, "N", ours, paper_n, count_within(ours, paper_n))
    for half, ours, paper_n in [
        ("Early", table1["n_early"], pv.N_EARLY),
        ("Late", table1["n_late"], pv.N_LATE),
    ]:
        add("A", half, "N", ours, paper_n, count_within(ours, paper_n))

    panel_b = table1["panel_b"]
    for week, paper_row in pv.TABLE1_PANEL_B.items():
        if paper_row[0] < MIN_WEEK_N_FOR_STATS:
            continue
        paper = dict(zip(pv.TABLE1_PANEL_B_COLUMNS, paper_row))
        for col in ["r_mean", "r_med", "r_sd", "s_mean", "s_med", "s_sd"]:
            variable = "r_abn" if col.startswith("r") else "surprise_pct"
            ours = panel_b.loc[week, col]
            add(
                "B",
                week,
                col,
                ours,
                paper[col],
                stat_within(ours, paper[col], variable),
            )
        ours = panel_b.loc[week, "r2"]
        add("B", week, "r2", ours, paper["r2"], r2_within(ours, paper["r2"]))

    panel_c = table1["panel_c"]
    for variable, paper_row in pv.TABLE1_PANEL_C.items():
        paper = dict(zip(pv.TABLE1_PANEL_C_COLUMNS, paper_row))
        for col in pv.TABLE1_PANEL_C_COLUMNS:
            ours = panel_c.loc[variable, col]
            if col == "N":
                ok = count_within(ours, paper[col])
            else:
                ok = stat_within(ours, paper[col], variable)
            add("C", variable, col, ours, paper[col], ok)
    return pd.DataFrame(
        cells,
        columns=[
            "Panel",
            "Row",
            "Statistic",
            "Group",
            "Ours",
            "Paper",
            "Within tolerance",
        ],
    )


def summarize_scorecard(card):
    """Cells compared and cells within tolerance, by statistic family and overall."""
    by_group = card.groupby("Group")["Within tolerance"].agg(["size", "sum"])
    by_group = by_group.reindex(SCORECARD_GROUPS).dropna().astype(int)
    by_group.loc["All cells"] = [len(card), int(card["Within tolerance"].sum())]
    by_group.columns = ["Cells", "Within tolerance"]
    by_group["Share"] = by_group["Within tolerance"] / by_group["Cells"]
    return by_group.rename_axis(index=None)


def scorecard_caption(summary, season):
    """Caption for the scorecard, with the overall counts from the summary."""
    total = summary.loc["All cells"]
    return (
        f"Table 1 replication scorecard, {season}: {int(total['Within tolerance'])} of "
        f"{int(total['Cells'])} cells ({total['Share'] * 100:.0f} percent) are within the "
        f"tolerances committed before any of our results existed, shown by statistic family."
    )


def write_scorecard(table1, season, output_dir=OUTPUT_DIR):
    """Write the grouped scorecard as LaTeX and every compared cell as CSV."""
    card = table1_scorecard(table1)
    summary = summarize_scorecard(card)
    save_table(
        summary,
        Path(output_dir) / f"table1_scorecard_{season}.tex",
        scorecard_caption(summary, season),
        f"tab:table1_scorecard_{season}",
        float_format="%.2f",
    )
    card.to_csv(Path(output_dir) / f"table1_scorecard_cells_{season}.csv", index=False)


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
            table1 = compute_table1(season_events)
            write_table1(table1, season)
            if season == REPLICATION_SEASON:
                write_scorecard(table1, season)
                if CRSP_FILE.exists():
                    flagged = events_with_later_split(
                        season_events, pd.read_parquet(CRSP_FILE)
                    )
                    split = build_split_check(season_events, flagged)
                    save_table(
                        split,
                        OUTPUT_DIR / f"table_split_check_{season}.tex",
                        split_caption(split, flagged, season),
                        f"tab:split_check_{season}",
                        float_format="%.2f",
                    )
        else:
            print(
                f"Skipping Table 1 for {season}: prices, industries or returns not built yet"
            )
    print(f"Wrote tables to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
