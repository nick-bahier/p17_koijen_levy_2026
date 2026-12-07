"""Shared wrapper around the language-model APIs used in the project.

One function, ``call_llm``, sends a prompt to Gemini or GPT-5 nano and returns
the reply together with everything the prediction log must record: the exact
model id and version, token counts, cost, and UTC timestamps of the request
and the reply. ``predict_llm.py`` (Tables 2-3 and the update) and the GEPA
optimization step (Table 6) both call it, so every model call in the project
is logged the same way.

Models (README, Extension): Opus 4.5 is not run. Gemini 2.5 Flash-Lite is
closed to new users, so its low-cost successor ``gemini-3.1-flash-lite`` is
used. GPT-5 nano is pinned to a dated snapshot so the model cannot change under
us during the project.
"""

import hashlib
import json
import re
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from settings import config

PROMPT_DIR = Path(__file__).parent / "prompts"

# Model registry. Prices are USD per million tokens, list prices checked on
# 2026-12-01: Gemini 3.1 Flash-Lite from Google's launch announcement
# (blog.google), GPT-5 nano from OpenAI's model page (developers.openai.com).
# Reasoning ("thinking") tokens are billed as output tokens.
MODELS = {
    "gemini": {
        "provider": "google",
        "model_id": "gemini-3.1-flash-lite",
        "temperature": 0.0,
        "usd_per_m_input": 0.25,
        "usd_per_m_output": 1.50,
    },
    "gpt5nano": {
        "provider": "openai",
        "model_id": "gpt-5-nano-2025-08-07",
        "temperature": None,  # GPT-5 models accept only their default temperature
        "usd_per_m_input": 0.05,
        "usd_per_m_output": 0.40,
    },
}

MAX_ATTEMPTS = 5
BACKOFF_SECONDS = 2.0
# Without a timeout a stalled connection blocks its worker for ever and the
# season run never finishes. A timed-out call is retried like any other failure.
REQUEST_TIMEOUT_SECONDS = 300


@dataclass
class LLMResponse:
    """A model reply plus the metadata the frozen prediction log records."""

    text: str
    model_id: str
    model_version: str
    temperature: float | None
    input_tokens: int
    output_tokens: int
    cost_usd: float
    requested_at_utc: datetime
    returned_at_utc: datetime


def load_prompt(prompt_id):
    """Return the text of a frozen prompt file, e.g. ``load_prompt("predict_v1")``."""
    return (PROMPT_DIR / f"{prompt_id}.txt").read_text(encoding="utf-8")


def prompt_sha256(prompt_id):
    """SHA-256 of a prompt file's bytes; logged with every prediction and checked in tests."""
    return hashlib.sha256((PROMPT_DIR / f"{prompt_id}.txt").read_bytes()).hexdigest()


def cost_usd(model_key, input_tokens, output_tokens):
    """Dollar cost of one call at the list prices in ``MODELS``."""
    m = MODELS[model_key]
    return (
        input_tokens * m["usd_per_m_input"] + output_tokens * m["usd_per_m_output"]
    ) / 1e6


def parse_prediction(text):
    """Extract the scalar ``predicted_return_pct`` from a model reply.

    Accepts a bare JSON object, JSON wrapped in a Markdown code fence, or extra
    text around it. Returns None if no number can be found, so the caller can
    log a missing prediction instead of crashing the season run.
    """
    match = re.search(r"\{.*?\}", text, flags=re.DOTALL)
    if match:
        try:
            value = json.loads(match.group(0)).get("predicted_return_pct")
            return float(value) if value is not None else None
        except (json.JSONDecodeError, TypeError, ValueError, AttributeError):
            pass
    match = re.search(r"predicted_return_pct\"?\s*[:=]\s*(-?\d+(?:\.\d+)?)", text)
    return float(match.group(1)) if match else None


def _client(provider):
    """Build an API client from the keys in ``.env``."""
    if provider == "google":
        from google import genai
        from google.genai import types

        return genai.Client(
            api_key=config("GEMINI_API_KEY"),
            http_options=types.HttpOptions(timeout=REQUEST_TIMEOUT_SECONDS * 1000),
        )
    from openai import OpenAI

    return OpenAI(api_key=config("OPENAI_API_KEY"), timeout=REQUEST_TIMEOUT_SECONDS)


_CLIENTS = {}


def _send(model_key, prompt, json_output):
    """Make one API call; return (text, model_version, input_tokens, output_tokens)."""
    m = MODELS[model_key]
    if m["provider"] not in _CLIENTS:
        _CLIENTS[m["provider"]] = _client(m["provider"])
    client = _CLIENTS[m["provider"]]
    if m["provider"] == "google":
        from google.genai import types

        cfg = types.GenerateContentConfig(
            temperature=m["temperature"],
            response_mime_type="application/json" if json_output else None,
        )
        r = client.models.generate_content(
            model=m["model_id"], contents=prompt, config=cfg
        )
        u = r.usage_metadata
        output_tokens = (u.candidates_token_count or 0) + (u.thoughts_token_count or 0)
        return (
            r.text or "",
            r.model_version or m["model_id"],
            u.prompt_token_count or 0,
            output_tokens,
        )
    kwargs = {"response_format": {"type": "json_object"}} if json_output else {}
    r = client.chat.completions.create(
        model=m["model_id"], messages=[{"role": "user", "content": prompt}], **kwargs
    )
    return (
        r.choices[0].message.content or "",
        r.model,
        r.usage.prompt_tokens,
        r.usage.completion_tokens,  # includes reasoning tokens
    )


def call_llm(model_key, prompt, json_output=False):
    """Send ``prompt`` to a model and return an ``LLMResponse``.

    Retries transient failures (rate limits, timeouts, server errors) with
    exponential backoff, up to ``MAX_ATTEMPTS``. ``requested_at_utc`` is the
    time of the attempt that succeeded, so the logged window is the real one.
    """
    m = MODELS[model_key]
    for attempt in range(1, MAX_ATTEMPTS + 1):
        requested = datetime.now(UTC)
        try:
            text, version, n_in, n_out = _send(model_key, prompt, json_output)
            break
        except Exception:
            if attempt == MAX_ATTEMPTS:
                raise
            time.sleep(BACKOFF_SECONDS * 2 ** (attempt - 1))
    return LLMResponse(
        text=text,
        model_id=m["model_id"],
        model_version=version,
        temperature=m["temperature"],
        input_tokens=n_in,
        output_tokens=n_out,
        cost_usd=cost_usd(model_key, n_in, n_out),
        requested_at_utc=requested,
        returned_at_utc=datetime.now(UTC),
    )
