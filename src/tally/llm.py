"""Single entry point for model calls. Logs one JSON line per request.

Plumbing only: makes the call, times it, writes usage to the log.
Decisions (prompt, schema, retries on invalid replies, cost formula) live elsewhere.
"""

import json
import os
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import anthropic
from dotenv import load_dotenv

load_dotenv()

MODEL = os.getenv("TALLY_MODEL", "claude-haiku-5-5")
PRIVATE_DIR = Path(os.getenv("TALLY_PRIVATE_DIR", "data/private"))
CALL_LOG = PRIVATE_DIR / "runs" / "llm_calls.jsonl"

_client: anthropic.Anthropic | None = None


def client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic()  # ANTHROPIC_API_KEY or `ant auth login`
    return _client


def complete(
    *,
    task: str,
    prompt_version: str,
    messages: list[dict[str, Any]],
    system: str | None = None,
    output_format: type | None = None,
    max_tokens: int = 4096,
    **kwargs: Any,
):
    """Call the model and log usage. Returns the SDK response object.

    output_format: a pydantic model -> uses messages.parse() and the reply is in
    `response.parsed_output`. Otherwise messages.create().
    Extra kwargs (e.g. output_config={"effort": "low"}) pass straight through.
    """
    params: dict[str, Any] = {"model": MODEL, "max_tokens": max_tokens, "messages": messages}
    if system:
        params["system"] = system
    params.update(kwargs)

    start = time.perf_counter()
    if output_format is not None:
        response = client().messages.parse(output_format=output_format, **params)
    else:
        response = client().messages.create(**params)
    latency_ms = round((time.perf_counter() - start) * 1000)

    _log(task, prompt_version, response, latency_ms, kwargs)
    return response


def _log(task: str, prompt_version: str, response: Any, latency_ms: int, extra: dict) -> None:
    usage = response.usage
    record = {
        "ts": datetime.now(UTC).isoformat(),
        "task": task,
        "prompt_version": prompt_version,
        "model": response.model,
        "input_tokens": usage.input_tokens,
        "output_tokens": usage.output_tokens,
        "cache_read_input_tokens": getattr(usage, "cache_read_input_tokens", None),
        "latency_ms": latency_ms,
        "stop_reason": response.stop_reason,
        "params": {k: v for k, v in extra.items() if k != "messages"},
    }
    CALL_LOG.parent.mkdir(parents=True, exist_ok=True)
    with CALL_LOG.open("a") as f:
        f.write(json.dumps(record, default=str) + "\n")
