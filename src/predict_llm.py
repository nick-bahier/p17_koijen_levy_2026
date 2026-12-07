"""Generate timestamped language-model predictions from transcripts or summaries.

Systems (one log file per season and system):

* ``{model}_full``: the model reads the full transcript and returns a scalar
  prediction of the event-day market-adjusted return (Table 2).
* ``{model}_summary``: the model first summarizes the transcript, then predicts
  from its own summary (Table 3; the paper's Table 3 also has each model
  summarize for itself).

Frozen prediction log
---------------------
Model output is random and costs money, and a reader may not have our API keys.
Every call appends one row to a CSV in ``data_manual/predictions/<season>/``
holding the prediction and its metadata (model id and version, prompt id and
SHA-256, temperature, tokens, cost, UTC request and reply times), but never the
transcript or summary text, which is copyrighted. The logs are committed. For
the live season, the commit time of a log is our proof that a prediction came
before the return.

By default this script makes no API calls: it rebuilds the tidy tables from the
committed logs. API calls happen only with ``--run``:

    python src/predict_llm.py                                    # rebuild tables
    python src/predict_llm.py --run --season 2025Q4 --system gemini_full --limit 20
    python src/predict_llm.py --run --live --season 2026Q3 --system gemini_full

Live mode (the update) writes to ``data_manual/predictions/<season>_live/`` and
only scores events whose event-day open is still in the future. Each reply is
then checked again before it is saved: a prediction whose ``returned_at_utc`` is
at or after its own event's open is dropped, so a request that starts at 9:29 ET
and returns at 9:31 never reaches the live log. Every row in a live log is
therefore a genuine out-of-sample prediction. A validation test re-checks the
committed log; committing it right after the run timestamps it in Git history.

Inputs: ``DATA_DIR/clean_events.parquet`` (``event_id``, ``season``,
``event_date``; built by ``clean_events.py``) and ``DATA_DIR/ciq_transcripts.parquet``
(``event_id``, ``text``; built by ``pull_transcript_text.py``). Outputs:
``DATA_DIR/predictions.parquet`` and ``DATA_DIR/summary_lengths.parquet``.

Seasons are the ones defined in ``settings.py``: the replication season 2025Q4
and the update season 2026Q3 (July to August 2026, the latest season for which
both I/B/E/S and Capital IQ have data on WRDS).
"""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, time
from zoneinfo import ZoneInfo

import pandas as pd

import llm_client
from settings import FIRST_REPORTING_MONDAY, MARKET_OPEN_ET, config

DATA_DIR = config("DATA_DIR")
MANUAL_DATA_DIR = config("MANUAL_DATA_DIR")
LOG_DIR = MANUAL_DATA_DIR / "predictions"
SUMMARY_DIR = DATA_DIR / "summaries"  # summary text: git-ignored, never committed

PREDICT_PROMPT = "predict_v1"
SUMMARIZE_PROMPT = "summarize_v1"
SYSTEMS = [f"{m}_{kind}" for m in llm_client.MODELS for kind in ("full", "summary")]
SEASONS = list(FIRST_REPORTING_MONDAY)  # ["2025Q4", "2026Q3"], from settings.py
FLUSH_EVERY = 25  # rows; bounds what a crash can lose
ET = ZoneInfo("America/New_York")


# ---------------------------------------------------------------------------
# Small pure helpers (unit tested in CI)
# ---------------------------------------------------------------------------
def build_prompt(prompt_text, document_kind, document):
    """Fill the frozen prompt with the document kind and append the document text.

    ``str.replace`` rather than ``str.format`` because the prompt contains a
    literal JSON object with braces.
    """
    return prompt_text.replace("{document}", document_kind) + document


def word_count(text):
    """Number of whitespace-separated words, used for the summary compression ratio."""
    return len(text.split())


def event_day_open_utc(event_date):
    """UTC time of the 9:30 ET open on the event date (handles daylight saving)."""
    h, m = map(int, MARKET_OPEN_ET.split(":"))
    local = datetime.combine(pd.Timestamp(event_date).date(), time(h, m), tzinfo=ET)
    return pd.Timestamp(local).tz_convert("UTC")


def returned_before_open(returned_at_utc, event_date):
    """True if a prediction came back before the open of its event day."""
    return pd.Timestamp(returned_at_utc) < event_day_open_utc(event_date)


def log_row(event_id, system, prompt_id, input_type, response, prediction=None):
    """One frozen-log row: the prediction and its metadata, never the text."""
    return {
        "event_id": event_id,
        "system": system,
        "model_id": response.model_id,
        "model_version": response.model_version,
        "prompt_id": prompt_id,
        "prompt_sha256": llm_client.prompt_sha256(prompt_id),
        "temperature": response.temperature,
        "input_type": input_type,
        "input_tokens": response.input_tokens,
        "output_tokens": response.output_tokens,
        "cost_usd": response.cost_usd,
        "requested_at_utc": response.requested_at_utc.isoformat(),
        "returned_at_utc": response.returned_at_utc.isoformat(),
        "prediction": prediction,
    }


# ---------------------------------------------------------------------------
# Loading inputs and logs
# ---------------------------------------------------------------------------
def load_events_with_text(season):
    """Events for one season joined to their transcript text."""
    events = pd.read_parquet(DATA_DIR / "clean_events.parquet")
    events = events[events["season"] == season]
    text = pd.read_parquet(
        DATA_DIR / "ciq_transcripts.parquet", columns=["event_id", "text"]
    )
    merged = events.merge(text, on="event_id", how="inner", validate="one_to_one")
    return merged[["event_id", "event_date", "text"]]


def log_path(season, name, live=False):
    """Path of one frozen log, e.g. ``data_manual/predictions/2025Q4/gemini_full.csv``."""
    return LOG_DIR / (f"{season}_live" if live else season) / f"{name}.csv"


def summary_text_path(season, model, live=False):
    """Local (git-ignored) file holding one model's summary text for a season."""
    return SUMMARY_DIR / f"{season}{'_live' if live else ''}_{model}.parquet"


def still_before_open(events, now=None):
    """Keep only events whose event-day open has not happened yet (live mode)."""
    now = pd.Timestamp(now or pd.Timestamp.now(tz="UTC"))
    return events[events["event_date"].map(event_day_open_utc) > now]


def load_log(path):
    """Read a frozen log, or an empty frame if it does not exist yet."""
    return pd.read_csv(path) if path.exists() else pd.DataFrame()


def append_rows(path, rows):
    """Append rows to a frozen log, writing the header only for a new file."""
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(path, mode="a", header=not path.exists(), index=False)


# ---------------------------------------------------------------------------
# API runs (only with --run)
# ---------------------------------------------------------------------------
def _run_parallel(tasks, worker, path, workers):
    """Run ``worker`` over ``tasks`` in threads, flushing finished rows to ``path``.

    A call that still fails after the wrapper's retries is reported and skipped,
    not raised: its event is simply absent from the log, so the next run retries
    it. Raising would discard paid-for replies that had not been flushed yet.
    """
    rows, done, failed = [], 0, 0
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(worker, *t) for t in tasks]
        try:
            for future in as_completed(futures):
                done += 1
                try:
                    row = future.result()
                except Exception as exc:  # noqa: BLE001 (any API error; reported)
                    failed += 1
                    print(f"  call failed, left for the next run: {exc!r:.200}")
                    continue
                if row is not None:  # None: a live reply that came back after the open
                    rows.append(row)
                if len(rows) >= FLUSH_EVERY:
                    append_rows(path, rows)
                    rows = []
                    print(f"  {done}/{len(tasks)} done")
        finally:
            # Also reached on Ctrl-C: keep what was paid for, stop what has not started.
            append_rows(path, rows)
            for future in futures:
                future.cancel()
    if failed:
        print(
            f"  {failed} of {len(tasks)} calls failed; rerun the same command to retry"
        )


def summarize(season, model, events, workers, live=False):
    """Summarize each transcript with ``model``; save text locally and lengths to the log."""
    path = log_path(season, f"{model}_summaries", live)
    have = set(load_log(path).get("event_id", []))
    todo = events[~events["event_id"].isin(have)]
    prompt = llm_client.load_prompt(SUMMARIZE_PROMPT)
    SUMMARY_DIR.mkdir(parents=True, exist_ok=True)
    text_path = summary_text_path(season, model, live)
    texts = (
        pd.read_parquet(text_path)
        if text_path.exists()
        else pd.DataFrame(columns=["event_id", "summary"])
    )

    new_texts = []

    def worker(event_id, transcript):
        r = llm_client.call_llm(model, build_prompt(prompt, "transcript", transcript))
        new_texts.append({"event_id": event_id, "summary": r.text})
        row = log_row(
            event_id, f"{model}_summaries", SUMMARIZE_PROMPT, "full_transcript", r
        )
        row.update(
            transcript_words=word_count(transcript), summary_words=word_count(r.text)
        )
        return row

    print(f"{season} {model} summaries: {len(todo)} to do, {len(have)} already logged")
    try:
        _run_parallel(
            list(todo.itertuples(index=False, name=None)), worker, path, workers
        )
    finally:
        all_texts = pd.concat([texts, pd.DataFrame(new_texts)])
        all_texts.drop_duplicates("event_id", keep="last").to_parquet(
            text_path, index=False
        )


def predict(season, system, limit=None, workers=8, live=False):
    """Run one system over a season's events, skipping events already in its log."""
    model, kind = system.rsplit("_", 1)
    events = load_events_with_text(season).sort_values("event_id")
    if live:
        events = still_before_open(events)
    event_dates = dict(zip(events["event_id"], events["event_date"]))
    events = events[["event_id", "text"]]
    if limit:
        events = events.head(limit)
    if kind == "summary":
        summarize(season, model, events, workers, live)
        summaries = pd.read_parquet(summary_text_path(season, model, live))
        events = (
            events[["event_id"]]
            .merge(summaries, on="event_id")
            .rename(columns={"summary": "text"})
        )

    path = log_path(season, system, live)
    have = set(load_log(path).get("event_id", []))
    todo = events[~events["event_id"].isin(have)]
    prompt = llm_client.load_prompt(PREDICT_PROMPT)
    document_kind = "transcript" if kind == "full" else "summary"
    input_type = "full_transcript" if kind == "full" else "own_summary"

    def worker(event_id, text):
        r = llm_client.call_llm(
            model, build_prompt(prompt, document_kind, text), json_output=True
        )
        # The batch-start filter is not enough: a reply can come back after the
        # open even though its request went out before it.
        if live and not returned_before_open(r.returned_at_utc, event_dates[event_id]):
            print(f"  {event_id}: reply came back after the open; not logged as live")
            return None
        return log_row(
            event_id,
            system,
            PREDICT_PROMPT,
            input_type,
            r,
            llm_client.parse_prediction(r.text),
        )

    print(f"{season} {system}: {len(todo)} to do, {len(have)} already logged")
    _run_parallel(list(todo.itertuples(index=False, name=None)), worker, path, workers)


# ---------------------------------------------------------------------------
# Tidy tables from the committed logs (default; no API calls)
# ---------------------------------------------------------------------------
def build_tables():
    """Combine the frozen logs into ``predictions.parquet`` and ``summary_lengths.parquet``."""
    preds, lengths = [], []
    for season in SEASONS:
        for live in (False, True):
            for system in SYSTEMS:
                df = load_log(log_path(season, system, live))
                if not df.empty:
                    preds.append(df.assign(season=season, live=live))
            for model in llm_client.MODELS:
                df = load_log(log_path(season, f"{model}_summaries", live))
                if not df.empty:
                    lengths.append(df.assign(season=season, live=live, model=model))
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    pred_cols = ["season", "live", "event_id", "system", "model_id", "model_version", "prompt_id",
                 "prompt_sha256", "temperature", "input_type", "input_tokens", "output_tokens",
                 "cost_usd", "requested_at_utc", "returned_at_utc", "prediction"]  # fmt: skip
    len_cols = ["season", "live", "event_id", "model", "transcript_words", "summary_words",
                "input_tokens", "output_tokens", "cost_usd"]  # fmt: skip
    predictions = pd.concat(preds) if preds else pd.DataFrame(columns=pred_cols)
    summary_lengths = pd.concat(lengths) if lengths else pd.DataFrame(columns=len_cols)
    predictions[pred_cols].to_parquet(DATA_DIR / "predictions.parquet", index=False)
    summary_lengths[len_cols].to_parquet(
        DATA_DIR / "summary_lengths.parquet", index=False
    )
    print(
        f"predictions: {len(predictions)} rows; summary lengths: {len(summary_lengths)} rows"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--run", action="store_true", help="call the APIs (costs money)"
    )
    parser.add_argument("--season", choices=SEASONS)
    parser.add_argument("--system", choices=SYSTEMS)
    parser.add_argument(
        "--limit", type=int, help="only the first N events (for trial runs)"
    )
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument(
        "--live", action="store_true", help="live log; only events before their open"
    )
    args, _ = parser.parse_known_args()  # settings.py also reads --ALL_CAPS options
    if args.run:
        if not (args.season and args.system):
            parser.error("--run needs --season and --system")
        predict(args.season, args.system, args.limit, args.workers, args.live)
    build_tables()


if __name__ == "__main__":
    main()
