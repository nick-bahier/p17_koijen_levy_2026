"""Extension: how much of each system's R² survives to the overnight, intraday and drift legs.

The paper scores every system on the close-to-close return. Most calls happen before the
open or after the close, so much of that move happens overnight, before anyone who read
the transcript could trade. This module reruns Tables 2, 5 and 6 on four returns,

    r_abn     close to close (the paper's return)
    r_abn_on  previous close to the event-day open
    r_abn_id  event-day open to close
    drift_5d  the five trading days after the event day

each with the paper's 99% bootstrap interval for R². Calls made during trading hours are
also reported on their own, since for them the open comes before the call. The open does
not come before the earnings release, which is usually out before the open, so the split
isolates the transcript signal but not the surprise, whose R² stays in the overnight leg.

Ranks of every return and of the surprise are taken over the whole season first, then the
sample is split, as in the paper (Eq. 8). Within one table, every cell uses the same
events, so the four returns are compared on identical calls. Model predictions enter as
they are, as in Part 4's Tables 5 and 6.
"""

from pathlib import Path

import pandas as pd

from settings import config

RETURNS = {
    "close to close": "r_abn",
    "overnight": "r_abn_on",
    "intraday": "r_abn_id",
    "5-day drift": "drift_5d",
}
CALLS = {
    "all calls": ["pre_open", "post_close", "intraday"],
    "outside trading hours": ["pre_open", "post_close"],
    "during trading hours": ["intraday"],
}
GEPA = ["gemini_gepa_mse", "gemini_gepa_mse_minus_cov"]
TABLES = {
    2: (["gemini_full", "gpt5nano_full"], ["all"]),
    5: (["gemini_summary", "gpt5nano_summary"], ["early", "late"]),
    6: (["gemini_summary", *GEPA], ["late"]),
}
MIN_EVENTS = 30  # smaller cells are left out rather than reported with a huge interval
COLUMNS = ["table", "half", "calls", "return", "signals", "n", "r2", "r2_lo", "r2_hi"]


def log_paths(number, season="2025Q4"):
    """The committed prediction logs a table needs, so dodo can wait until they exist."""
    folder = Path(config("MANUAL_DATA_DIR")) / "predictions" / season
    return [folder / f"{system}.csv" for system in TABLES[number][0]]


def load_predictions(season="2025Q4"):
    """Retrospective predictions for one season, with Part 4's GEPA logs when they exist."""
    preds = pd.read_parquet(Path(config("DATA_DIR")) / "predictions.parquet")
    folder = Path(config("MANUAL_DATA_DIR")) / "predictions" / season
    gepa = [
        pd.read_csv(folder / f"{system}.csv").assign(season=season, live=False)
        for system in GEPA
        if (folder / f"{system}.csv").exists()
    ]
    preds = pd.concat([preds, *gepa], ignore_index=True)
    return preds[(preds["season"] == season) & ~preds["live"].astype(bool)]


def ranked_sample(events, predictions, systems, season="2025Q4"):
    """Rank returns and surprise over the season, then keep events every system scored."""
    from regression import percentile_rank  # Part 4's module, imported on use

    data = events[events["season"] == season].set_index(
        "event_id", verify_integrity=True
    )
    data = data.copy()
    for col in [*RETURNS.values(), "surprise_pct"]:
        data[col] = percentile_rank(data[col].astype(float))
    wide = predictions.pivot(index="event_id", columns="system", values="prediction")
    data = data.join(wide.reindex(columns=systems), how="inner")
    return data.dropna(subset=[*RETURNS.values(), "surprise_pct", *systems])


def leg_table(events, predictions, number, season="2025Q4"):
    """R² and its 99% interval for every system, return, half and group of calls."""
    from regression import fit_regression

    systems, halves = TABLES[number]
    data = ranked_sample(events, predictions, systems, season)
    specs = [["surprise_pct"], *[[m] for m in systems],
             *[[m, "surprise_pct"] for m in systems]]  # fmt: skip
    rows = []
    for half in halves:
        in_half = data if half == "all" else data[data["half"] == half]
        for calls, sessions in CALLS.items():
            sample = in_half[in_half["session"].isin(sessions)]
            if len(sample) < MIN_EVENTS:
                continue
            for name, col in RETURNS.items():
                for terms in specs:
                    fit, ci = fit_regression(sample, col, terms)
                    rows.append(
                        {"table": number, "half": half, "calls": calls, "return": name,
                         "signals": " + ".join(terms), "n": int(fit.nobs),
                         "r2": fit.rsquared, "r2_lo": ci["r2"][0], "r2_hi": ci["r2"][1]}
                    )  # fmt: skip
    out = pd.DataFrame(rows, columns=COLUMNS)
    out.attrs["matched"] = len(data)  # events every system scored, before any split
    return out


def caption(result, number, season):
    """Caption for one table, with the event counts computed from the result."""
    head = f"Table {number} rerun on each return leg, {season}. "
    if result.empty:
        return head + (
            f"No group of calls reaches {MIN_EVENTS} events that every system scored "
            f"(matched events = {result.attrs.get('matched', 0):,}), and thus no cell is "
            f"reported yet."
        )
    n = result.groupby(["half", "calls"])["n"].first()
    counts = "; ".join(
        ("" if half == "all" else f"{half} half, ")
        + ", ".join(
            f"{calls} N = {n[half, calls]:,}" for calls in CALLS if (half, calls) in n
        )
        for half in result["half"].unique()
    )
    return head + (
        f"Cells are R$^2$ with the 99 percent bootstrap interval in brackets. Returns and "
        f"the surprise are ranked over the whole season before the sample is split, and "
        f"every cell in a group of calls uses the same events ({counts}). Calls during "
        f"trading hours start after the open, but the earnings release usually comes "
        f"before it, so the surprise is public at the open for those calls too."
    )


def to_latex(result, path, number, season="2025Q4"):
    """A LaTeX table float, one row per (half, calls, signals), one column per return."""
    if (
        result.empty
    ):  # too few matched events, an empty table that still has its caption
        wide = pd.DataFrame(columns=list(RETURNS))
    else:
        cells = result.assign(
            cell=lambda d: d.apply(
                lambda r: f"{r.r2:.3f} [{r.r2_lo:.3f}, {r.r2_hi:.3f}]", axis=1
            )
        )
        wide = cells.pivot(
            index=["half", "calls", "signals"], columns="return", values="cell"
        ).reindex(columns=list(RETURNS))
    latex = wide.to_latex(
        caption=caption(result, number, season),
        label=f"tab:extension_legs_table{number}_{season}",
        position="htbp",
        escape=True,
    )
    Path(path).write_text(latex)


def build(number, season="2025Q4"):
    """Write one table's results as CSV and LaTeX from cached data, with no model calls."""
    events = pd.read_parquet(Path(config("DATA_DIR")) / "clean_events.parquet")
    result = leg_table(events, load_predictions(season), number, season)
    out = Path(config("OUTPUT_DIR"))
    out.mkdir(parents=True, exist_ok=True)
    stem = f"extension_legs_table{number}_{season}"
    result.to_csv(out / f"{stem}.csv", index=False)
    to_latex(result, out / f"{stem}.tex", number, season)
