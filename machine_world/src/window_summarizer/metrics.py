"""Channel fact extraction — numerical observations only."""

from __future__ import annotations

import numpy as np

from window_summarizer.channel_metadata import CHANNEL_METADATA


def channel_unit(name: str) -> str:
    meta = CHANNEL_METADATA.get(name, {})
    return str(meta.get("unit", ""))


def summarize_channel_facts(name: str, values: list[float]) -> dict[str, float | str]:
    arr = np.asarray(values, dtype=float)
    return {
        "mean": round(float(arr.mean()), 4),
        "min": round(float(arr.min()), 4),
        "max": round(float(arr.max()), 4),
        "std": round(float(arr.std()), 4) if len(arr) > 1 else 0.0,
        "first": round(float(arr[0]), 4),
        "last": round(float(arr[-1]), 4),
        "delta": round(float(arr[-1] - arr[0]), 4),
        "unit": channel_unit(name),
    }
