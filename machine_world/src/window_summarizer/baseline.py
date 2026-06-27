"""Baseline comparison against prior windows of history."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

import numpy as np

from window_summarizer.timeutils import parse_ts


def _samples_in_range(
    all_samples: list[dict[str, Any]],
    start: datetime,
    end: datetime,
    mode_filter: str | None = None,
) -> list[dict[str, Any]]:
    selected = []
    for sample in all_samples:
        ts = parse_ts(sample["timestamp"])
        if start <= ts < end:
            if mode_filter is None or sample.get("mode") == mode_filter:
                selected.append(sample)
    return selected


def _channel_mean(samples: list[dict[str, Any]], channel: str) -> float | None:
    values = [s["telemetry"][channel] for s in samples if channel in s.get("telemetry", {})]
    if not values:
        return None
    return float(np.mean(values))


def compare_to_baseline(
    window_samples: list[dict[str, Any]],
    prior_samples: list[dict[str, Any]],
    channel: str,
) -> dict[str, Any] | None:
    """Compare current window mean to baseline mean for one channel."""
    if not window_samples or not prior_samples:
        return None

    current_values = [
        s["telemetry"][channel] for s in window_samples if channel in s.get("telemetry", {})
    ]
    baseline_values = [
        s["telemetry"][channel] for s in prior_samples if channel in s.get("telemetry", {})
    ]
    if not current_values or not baseline_values:
        return None

    current_mean = float(np.mean(current_values))
    baseline_mean = float(np.mean(baseline_values))
    delta = current_mean - baseline_mean
    if abs(baseline_mean) > 1e-9:
        relative_pct = (delta / abs(baseline_mean)) * 100.0
    else:
        relative_pct = 0.0 if abs(delta) < 1e-9 else None

    direction = "stable"
    threshold = max(abs(baseline_mean) * 0.005, 0.01)
    if delta > threshold:
        direction = "higher"
    elif delta < -threshold:
        direction = "lower"

    result: dict[str, Any] = {
        "current_mean": round(current_mean, 4),
        "baseline_mean": round(baseline_mean, 4),
        "delta": round(delta, 4),
        "direction": direction,
    }
    if relative_pct is not None:
        result["relative_change_pct"] = round(relative_pct, 2)
    return result


def build_baselines_for_window(
    all_samples: list[dict[str, Any]],
    window_samples: list[dict[str, Any]],
    channel_names: list[str],
    baseline_hours: tuple[float, ...] = (6.0, 24.0),
) -> dict[str, dict[str, dict[str, Any]]]:
    """
    Build baseline comparisons for multiple lookback horizons.

    Returns nested dict: { "6h": { channel: comparison }, "24h": {...}, "same_mode": {...} }
    """
    if not window_samples:
        return {}

    window_start = parse_ts(window_samples[0]["timestamp"])
    dominant_mode = max(
        {s["mode"] for s in window_samples},
        key=lambda m: sum(1 for s in window_samples if s["mode"] == m),
    )

    out: dict[str, dict[str, dict[str, Any]]] = {}

    for hours in baseline_hours:
        label = f"{int(hours)}h" if hours == int(hours) else f"{hours}h"
        start = window_start - timedelta(hours=hours)
        prior = _samples_in_range(all_samples, start, window_start)
        if len(prior) < 2:
            continue
        channel_baselines = {}
        for ch in channel_names:
            cmp = compare_to_baseline(window_samples, prior, ch)
            if cmp:
                channel_baselines[ch] = cmp
        if channel_baselines:
            out[label] = channel_baselines

    same_mode_prior = _samples_in_range(
        all_samples,
        window_start - timedelta(hours=max(baseline_hours)),
        window_start,
        mode_filter=dominant_mode,
    )
    if len(same_mode_prior) >= 2:
        channel_baselines = {}
        for ch in channel_names:
            cmp = compare_to_baseline(window_samples, same_mode_prior, ch)
            if cmp:
                channel_baselines[ch] = cmp
        if channel_baselines:
            out["same_mode"] = channel_baselines

    return out
