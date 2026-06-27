"""Behavior-oriented derived features per channel."""

from __future__ import annotations

from typing import Any, Literal

import numpy as np

Trend = Literal["rising", "falling", "stable", "oscillating"]
Monotonicity = Literal["increasing", "decreasing", "mixed", "flat"]
Persistence = Literal["persistent", "transient", "stable"]


def classify_trend(values: np.ndarray, duration_hours: float) -> Trend:
    if len(values) < 2 or duration_hours <= 0:
        return "stable"

    span = float(values.max() - values.min())
    noise = float(np.std(values)) if len(values) > 2 else 0.0
    delta = float(values[-1] - values[0])
    threshold = max(noise * 0.5, span * 0.05, abs(float(values.mean())) * 0.002)

    if span > threshold * 3 and noise > span * 0.25:
        return "oscillating"
    if delta > threshold:
        return "rising"
    if delta < -threshold:
        return "falling"
    return "stable"


def classify_monotonicity(values: np.ndarray) -> Monotonicity:
    if len(values) < 2:
        return "flat"
    diffs = np.diff(values)
    pos = int(np.sum(diffs > 0))
    neg = int(np.sum(diffs < 0))
    total = len(diffs)
    if pos > total * 0.75:
        return "increasing"
    if neg > total * 0.75:
        return "decreasing"
    if pos + neg == 0:
        return "flat"
    return "mixed"


def classify_persistence(values: np.ndarray, trend: Trend) -> Persistence:
    if trend in ("rising", "falling") and len(values) >= 3:
        diffs = np.diff(values)
        if trend == "rising":
            consistent = float(np.sum(diffs > 0)) / max(1, len(diffs))
        else:
            consistent = float(np.sum(diffs < 0)) / max(1, len(diffs))
        if consistent >= 0.65:
            return "persistent"
        return "transient"
    if trend == "oscillating":
        return "transient"
    return "stable"


def volatility(values: np.ndarray) -> float:
    if len(values) < 2:
        return 0.0
    mean = abs(float(values.mean()))
    std = float(values.std())
    if mean > 1e-9:
        return round(std / mean, 4)
    return round(std, 4)


def rate_of_change_per_hour(delta: float, duration_hours: float) -> float:
    if duration_hours <= 0:
        return 0.0
    return round(delta / duration_hours, 4)


def build_channel_behavior(
    values: list[float],
    duration_hours: float,
    baseline_comparison: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    arr = np.asarray(values, dtype=float)
    trend = classify_trend(arr, duration_hours)
    delta = float(arr[-1] - arr[0]) if len(arr) else 0.0

    behavior: dict[str, Any] = {
        "trend": trend,
        "rate_of_change_per_hour": rate_of_change_per_hour(delta, duration_hours),
        "volatility": volatility(arr),
        "persistence": classify_persistence(arr, trend),
        "monotonicity": classify_monotonicity(arr),
    }

    if baseline_comparison:
        behavior["baseline_comparison"] = baseline_comparison

    return behavior
