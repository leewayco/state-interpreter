"""Load telemetry samples from simulate output."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from window_summarizer.normalize import normalize_sample


def load_samples(source: Path | str | list[dict[str, Any]] | dict[str, Any]) -> list[dict[str, Any]]:
    """
    Parse samples from simulate JSON.

    Accepts a raw list, or wrapped ``{"samples": [...]}`` from random scenario output.
    Strips ``ground_truth`` and clamps bounded actuator values for LLM-facing use.
    """
    data: Any
    source_metadata: dict[str, Any] | None = None

    if isinstance(source, Path):
        data = json.loads(source.read_text(encoding="utf-8"))
    elif isinstance(source, str):
        data = json.loads(source)
    elif isinstance(source, dict):
        data = source
    elif isinstance(source, list):
        return [normalize_sample(_strip_ground_truth(s)) for s in source]
    else:
        raise TypeError(f"Unsupported source type: {type(source)}")

    if isinstance(data, dict) and "samples" in data:
        samples = data["samples"]
        source_metadata = data.get("scenario_metadata")
    elif isinstance(data, list):
        samples = data
    else:
        raise ValueError("Expected JSON array of samples or object with 'samples' key")

    normalized = [normalize_sample(_strip_ground_truth(s)) for s in samples]
    if source_metadata is not None:
        for s in normalized:
            s["_source_metadata"] = source_metadata
    return normalized


def extract_source_metadata(samples: list[dict[str, Any]]) -> dict[str, Any] | None:
    for sample in samples:
        if "_source_metadata" in sample:
            return sample["_source_metadata"]
    return None


def _strip_ground_truth(sample: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in sample.items() if k not in ("ground_truth", "_source_metadata")}
