"""Score whole earnings calls, prepared remarks and Q&A with the LM dictionary."""

import re

import numpy as np
import pandas as pd

from regression import fit_regression, percentile_rank
from settings import config
from tables56 import LOSSES

QA = re.compile(
    r"^[ \t]*(?:questions?[- &]+(?:and[- ]+)?answers?|q\s*&\s*a)(?:[ -]+session)?[ \t]*[:.]?[ \t]*\r?$",
    re.IGNORECASE | re.MULTILINE,
)
SECTIONS = ["full", "prepared", "qa"]
RETURNS = ["r_abn", "r_abn_on", "r_abn_id"]


def tone(text, positive, negative):
    """Return net sentiment divided by the count of matched words."""
    if not isinstance(text, str):
        return np.nan
    tokens = re.findall(r"[A-Z]+", text.upper())
    pos = sum(word in positive for word in tokens)
    neg = sum(word in negative for word in tokens)
    return (pos - neg) / (pos + neg) if pos + neg else np.nan


def score_calls(events, transcripts, dictionary):
    """Use section text when supplied, otherwise split on a standalone Q&A heading."""
    positive = set(dictionary.loc[dictionary.Positive > 0, "Word"])
    negative = set(dictionary.loc[dictionary.Negative > 0, "Word"])
    if "event_id" in transcripts:
        keys = ["event_id"]
    elif "transcript_id" in transcripts and "transcript_id" in events:
        keys = ["transcript_id"]
    else:
        keys = ["keydevid", "companyid"]
    calls = events[list(dict.fromkeys(["event_id", *keys]))].merge(
        transcripts, on=keys, validate="one_to_one" if keys == ["event_id"] else "many_to_one", how="left"
    )
    missing_qa = 0
    matched = 0
    rows = []
    for call in calls.itertuples():
        text = call.text
        prepared = getattr(call, "prepared", None)
        qa = getattr(call, "qa", None)
        if isinstance(text, str) and (pd.isna(prepared) or pd.isna(qa)):
            parts = QA.split(text, maxsplit=1)
            if len(parts) == 2:
                prepared = parts[0] if pd.isna(prepared) else prepared
                qa = parts[1] if pd.isna(qa) else qa
        if isinstance(text, str) and text.strip():
            matched += 1
            if not isinstance(qa, str) or not qa.strip():
                missing_qa += 1
        rows.append(
            [
                call.event_id,
                *(tone(s, positive, negative) for s in (text, prepared, qa)),
            ]
        )
    print(f"Missing Q&A text in {missing_qa} of {matched} matched calls.")
    return pd.DataFrame(rows, columns=["event_id", *SECTIONS])


def compare(events, scores, predictions, number):
    """Compare all signals and return legs on identical events within each panel."""
    systems = {
        "baseline": [],
        2: ["gemini_full", "gpt5nano_full"],
        5: ["gemini_summary", "gpt5nano_summary"],
        6: ["gemini_summary", *["gemini_gepa_" + loss for loss in LOSSES]],
    }[number]
    data = (
        events.loc[events.season == "2025Q4"]
        .set_index("event_id", verify_integrity=True)
        .copy()
    )
    numeric = [*RETURNS, "surprise_pct"]
    data[numeric] = (
        data[numeric].replace([np.inf, -np.inf], np.nan).apply(percentile_rank)
    )
    data = data.join(scores.set_index("event_id", verify_integrity=True)[SECTIONS])
    if systems:
        pred = predictions.loc[
            (predictions.season == "2025Q4")
            & ~predictions.live
            & predictions.system.isin(systems)
        ]
        wide = pred.pivot(index="event_id", columns="system", values="prediction")
        data = data.join(wide[systems])
    data = data.replace([np.inf, -np.inf], np.nan).dropna(
        subset=[*numeric, *systems, *SECTIONS]
    )
    specs = [
        ["surprise_pct"],
        *[[m] for m in systems],
        *[[m, "surprise_pct"] for m in systems],
    ]
    for section in SECTIONS:
        specs += [
            [section],
            [section, "surprise_pct"],
            *[[section, m] for m in systems],
        ]
    halves = {"baseline": ["all"], 2: ["all"], 5: ["early", "late"], 6: ["late"]}[number]
    rows = []
    for half in halves:
        sample = data if half == "all" else data[data.half == half]
        for leg in RETURNS:
            for terms in specs:
                fit, ci = fit_regression(sample, leg, terms)
                rows.append(
                    [
                        half,
                        leg,
                        " + ".join(terms),
                        int(fit.nobs),
                        fit.rsquared,
                        *ci["r2"],
                    ]
                )
    return pd.DataFrame(
        rows, columns=["half", "return", "signals", "n", "r2", "lo99", "hi99"]
    )


def build_scores():
    """Save event scores without transcript text."""
    data = config("DATA_DIR")
    scores = score_calls(
        *(
            pd.read_parquet(data / name)
            for name in (
                "clean_events.parquet",
                "ciq_transcripts.parquet",
                "lm_dictionary.parquet",
            )
        )
    )
    scores.to_parquet(data / "lm_scores.parquet", index=False)


def build_comparison(number):
    """Write the matched-sample comparison for one paper table."""
    data, out = config("DATA_DIR"), config("OUTPUT_DIR")
    events, scores = (
        pd.read_parquet(data / name)
        for name in ("clean_events.parquet", "lm_scores.parquet")
    )
    predictions = None if number == "baseline" else pd.read_parquet(data / "predictions.parquet")
    if number == 6:
        folder = config("MANUAL_DATA_DIR") / "predictions" / "2025Q4"
        logs = [
            pd.read_csv(folder / f"gemini_gepa_{loss}.csv").assign(
                season="2025Q4", live=False
            )
            for loss in LOSSES
        ]
        predictions = pd.concat([predictions, *logs], ignore_index=True)
    result = compare(events, scores, predictions, number)
    out.mkdir(parents=True, exist_ok=True)
    stem = "sentiment_baseline" if number == "baseline" else f"sentiment_table{number}"
    result.to_csv(out / f"{stem}.csv", index=False)
    result["estimate"] = [
        f"{row.r2:.3f} [{row.lo99:.3f}, {row.hi99:.3f}]" for row in result.itertuples()
    ]
    display = result.pivot(index=["half", "signals", "n"], columns="return", values="estimate")
    display[RETURNS].rename(columns=dict(zip(RETURNS, ["Daily", "Overnight", "Intraday"]))).to_latex(
        out / f"{stem}.tex", escape=True
    )
