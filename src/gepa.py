"""Train Table 6 prompts on early events and log late predictions on explicit request."""

import argparse
import hashlib
import json

import numpy as np
import pandas as pd

from regression import percentile_rank
from settings import RANDOM_SEED, config
from tables56 import LOSSES

SEED_PROMPT = (
    "Use the earnings call summary to estimate the market reaction beyond the EPS surprise. "
    "Predict the residual of the announcement return percentile rank after controlling "
    "for the surprise rank, in rank units (e.g. -0.10)."
)


def score(target, predicted, loss):
    """Return per-event negative squared error plus the optional covariance term."""
    value = -((target - predicted) ** 2)
    if loss == "mse_minus_cov":
        value += (target - target.mean()) * (predicted - predicted.mean())
    return value


def training_set(events, summaries):
    """Fit surprise controls using only early returns and early surprise ranks."""
    early = events.loc[
        (events.season == "2025Q4") & (events.half == "early"),
        ["event_id", "surprise_pct", "r_abn"],
    ].dropna()
    early = early.merge(summaries, on="event_id", validate="one_to_one").dropna(
        subset=["summary"]
    )
    early = early.sort_values("event_id").reset_index(drop=True)
    if len(early) < 6 or early.surprise_pct.nunique() < 2:
        raise ValueError("Need six early summaries and varying surprises.")
    x = np.column_stack([np.ones(len(early)), percentile_rank(early.surprise_pct)])
    y = percentile_rank(early.r_abn)
    early["target"] = y - x @ np.linalg.lstsq(x, y, rcond=None)[0]
    return early


def optimize(early, loss, rounds, batch, predict, reflect):
    """Mutate frontier prompts and choose by mean score on held-out early events."""
    if rounds < 1 or batch < 2 or loss not in LOSSES:
        raise ValueError(
            "Choose a supported loss, positive rounds and batch size >= 2."
        )
    rng = np.random.default_rng(RANDOM_SEED)
    ids = rng.permutation(len(early))
    holdout = early.iloc[ids[: len(ids) // 3]]
    train = early.iloc[ids[len(holdout) :]]

    def evaluate(prompt, rows):
        """Evaluate one prompt on matched summaries and residuals."""
        predictions = np.array([predict(prompt, s) for s in rows.summary])
        return predictions, score(rows.target.to_numpy(), predictions, loss)

    prompts = [SEED_PROMPT]
    frontier = [evaluate(SEED_PROMPT, holdout)[1]]
    for _ in range(rounds):
        scores = np.stack(frontier)
        wins = scores == scores.max(axis=0)
        weights = (wins / wins.sum(axis=0)).sum(axis=1)
        parent = prompts[rng.choice(len(prompts), p=weights / weights.sum())]
        sample = train.iloc[
            rng.choice(len(train), min(batch, len(train)), replace=False)
        ]
        predictions, before = evaluate(parent, sample)
        feedback = sample[["summary", "target"]].assign(prediction=predictions)
        candidate = reflect(parent, feedback.to_json(orient="records"), loss)
        if evaluate(candidate, sample)[1].mean() > before.mean():
            prompts.append(candidate)
            frontier.append(evaluate(candidate, holdout)[1])
    return prompts[np.argmax(np.mean(frontier, axis=1))]


def run(action, loss, rounds, batch, season="2025Q4"):
    """Use Nick's model client and store only prompts and prediction metadata in Git."""
    if action == "train" and season != "2025Q4":
        raise ValueError("Train on 2025Q4 and reuse the frozen prompt for the update.")

    import llm_client

    from predict_llm import append_rows, load_log, summary_text_path

    events = pd.read_parquet(config("DATA_DIR") / "clean_events.parquet")
    summaries = pd.read_parquet(summary_text_path(season, "gemini"))
    root = config("MANUAL_DATA_DIR")
    prompt_file = root / "prompts" / f"gepa_{loss}.txt"

    def call(prompt, summary):
        """Get a finite residual prediction and its API metadata."""
        request = (
            prompt
            + '\nReturn JSON with one numeric field "prediction".\nSummary:\n'
            + summary
        )
        reply = llm_client.call_llm("gemini", request, json_output=True)
        value = float(json.loads(reply.text)["prediction"])
        if not np.isfinite(value):
            raise ValueError("Gemini returned a nonfinite prediction.")
        return value, reply

    def reflect(prompt, feedback, objective):
        """Ask Gemini for a revised instruction using early examples only."""
        return llm_client.call_llm(
            "gemini",
            f"Revise the instruction to minimize {objective}. "
            "Return only general instructions. Omit company-specific examples.\n"
            f"Instruction: {prompt}\nEarly examples: {feedback}",
        ).text.strip()

    if action == "train":
        if prompt_file.exists():
            raise FileExistsError(f"Prompt already frozen: {prompt_file}")
        early = training_set(events, summaries)
        prompt = optimize(
            early, loss, rounds, batch, lambda p, s: call(p, s)[0], reflect
        )
        prompt_file.parent.mkdir(parents=True, exist_ok=True)
        with prompt_file.open("x") as out:
            out.write(prompt)
        return

    prompt = prompt_file.read_text()
    digest = hashlib.sha256(prompt.encode()).hexdigest()
    system = f"gemini_gepa_{loss}"
    log = root / "predictions" / season / f"{system}.csv"
    old = load_log(log)
    if not old.empty and not old.prompt_sha256.eq(digest).all():
        raise ValueError("Existing predictions use a different prompt.")
    late = events.loc[(events.season == season) & (events.half == "late"), ["event_id"]]
    late = late.merge(summaries, on="event_id", validate="one_to_one")
    for row in late.loc[~late.event_id.isin(old.get("event_id", []))].itertuples():
        value, reply = call(prompt, row.summary)
        append_rows(
            log,
            [
                {
                    "event_id": row.event_id,
                    "system": system,
                    "prediction": value,
                    "model_id": reply.model_id,
                    "model_version": reply.model_version,
                    "prompt_id": prompt_file.stem,
                    "prompt_sha256": digest,
                    "temperature": reply.temperature,
                    "input_type": "own_summary",
                    "input_tokens": reply.input_tokens,
                    "output_tokens": reply.output_tokens,
                    "cost_usd": reply.cost_usd,
                    "requested_at_utc": reply.requested_at_utc.isoformat(),
                    "returned_at_utc": reply.returned_at_utc.isoformat(),
                }
            ],
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["train", "evaluate"])
    parser.add_argument("loss", choices=LOSSES)
    parser.add_argument("--rounds", type=int, default=2)
    parser.add_argument("--batch", type=int, default=4)
    parser.add_argument("--season", choices=["2025Q4", "2026Q3"], default="2025Q4")
    args = parser.parse_args()
    run(args.action, args.loss, args.rounds, args.batch, args.season)
