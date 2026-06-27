"""Load telemetry samples from simulate output."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_samples(source: Path | str | list[dict[str, Any]] | dict[str, Any]) -> list[dict[str, Any]]:
    """
    Parse samples from simulate JSON.

    Accepts a raw list, or wrapped ``{"samples": [...]}`` from random scenario output.
    Strips ``ground_truth`` — summaries must not pass hidden state to the LLM path.
    """
    if isinstance(source, Path):
        data = json.loads(source.read_text(encoding="utf-8"))
    elif isinstance(source, str):
        data = json.loads(source)
    elif isinstance(source, dict):
        data = source
    elif isinstance(source, list):
        return [_strip_ground_truth(s) for s in source]
    else:
        raise TypeError(f"Unsupported source type: {type(source)}")

    if isinstance(data, dict) and "samples" in data:
        samples = data["samples"]
    elif isinstance(data, list):
        samples = data
    else:
        raise ValueError("Expected JSON array of samples or object with 'samples' key")

    return [_strip_ground_truth(s) for s in samples]


def _strip_ground_truth(sample: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in sample.items() if k != "ground_truth"}
