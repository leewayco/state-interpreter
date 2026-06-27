"""Normalize telemetry for LLM-facing summaries."""

from __future__ import annotations

from typing import Any

PERCENT_CHANNELS = frozenset({"IGV_cmd", "IGV_act", "RV"})


def clamp_percent(value: float) -> float:
    return max(0.0, min(100.0, float(value)))


def normalize_telemetry(telemetry: dict[str, float]) -> dict[str, float]:
    """Clamp bounded actuators; expose only physically valid observed values."""
    out = dict(telemetry)
    for key in PERCENT_CHANNELS:
        if key in out:
            out[key] = round(clamp_percent(out[key]), 4)
    return out


def normalize_sample(sample: dict[str, Any]) -> dict[str, Any]:
    normalized = dict(sample)
    if "telemetry" in normalized:
        normalized["telemetry"] = normalize_telemetry(normalized["telemetry"])
    return normalized


def normalize_samples(samples: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [normalize_sample(s) for s in samples]
