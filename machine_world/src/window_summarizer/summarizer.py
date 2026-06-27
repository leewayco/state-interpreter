"""Core window summarization engine."""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timedelta
from typing import Any

from window_summarizer.events import (
    detect_coordination_notes,
    detect_mode_transitions,
    detect_notable_events,
)
from window_summarizer.metrics import summarize_channel
from window_summarizer.types import OperationalSummary, WindowSummary


def _parse_ts(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def _dominant_mode(samples: list[dict[str, Any]]) -> str:
    counts = Counter(s["mode"] for s in samples)
    return counts.most_common(1)[0][0]


def _split_windows(
    samples: list[dict[str, Any]], window_minutes: float
) -> list[list[dict[str, Any]]]:
    if not samples:
        return []

    sorted_samples = sorted(samples, key=lambda s: s["timestamp"])
    window_delta = timedelta(minutes=window_minutes)
    windows: list[list[dict[str, Any]]] = []
    current: list[dict[str, Any]] = []
    window_start: datetime | None = None

    for sample in sorted_samples:
        ts = _parse_ts(sample["timestamp"])
        if window_start is None:
            window_start = ts
            current = [sample]
            continue

        if ts - window_start >= window_delta:
            if current:
                windows.append(current)
            window_start = ts
            current = [sample]
        else:
            current.append(sample)

    if current:
        windows.append(current)

    return windows


def summarize_window(samples: list[dict[str, Any]]) -> WindowSummary:
    """Summarize one window of telemetry samples."""
    start_ts = samples[0]["timestamp"]
    end_ts = samples[-1]["timestamp"]
    duration_min = (_parse_ts(end_ts) - _parse_ts(start_ts)).total_seconds() / 60.0
    duration_hours = max(duration_min / 60.0, 1.0 / 3600.0)

    channel_names = sorted(samples[0]["telemetry"].keys())
    channels = {}
    for name in channel_names:
        values = [s["telemetry"][name] for s in samples if name in s["telemetry"]]
        if values:
            channels[name] = summarize_channel(name, values, duration_hours)

    recycle_count = sum(1 for s in samples if s.get("recycle_active"))

    return WindowSummary(
        window_start=start_ts,
        window_end=end_ts,
        duration_minutes=round(duration_min, 2),
        sample_count=len(samples),
        dominant_mode=_dominant_mode(samples),
        recycle_active_fraction=recycle_count / len(samples),
        mode_transitions=detect_mode_transitions(samples),
        channels=channels,
        notable_events=detect_notable_events(samples),
        coordination_notes=detect_coordination_notes(samples),
    )


def _cross_window_notes(windows: list[WindowSummary]) -> list[str]:
    """Trends spanning multiple windows."""
    notes: list[str] = []
    if len(windows) < 2:
        return notes

    pairs = [
        ("IGV_act", "IGV opening effort"),
        ("I", "drive current"),
        ("V_x", "radial vibration (X)"),
        ("T_d", "discharge temperature"),
        ("T_brg", "bearing metal temperature"),
    ]

    for key, label in pairs:
        first_w = windows[0].channels.get(key)
        last_w = windows[-1].channels.get(key)
        if not first_w or not last_w:
            continue
        delta = last_w.mean - first_w.mean
        if key == "IGV_act" and delta > 4:
            notes.append(
                f"Over the interval, {label} mean rose ≈ {delta:.1f} — "
                "efficiency loss or higher demand may be developing."
            )
        elif key == "V_x" and delta > 0.4:
            notes.append(
                f"Over the interval, {label} mean rose ≈ {delta:.1f} — "
                "worth tracking trend; fouling or balance effects possible."
            )
        elif key == "T_brg" and delta > 4:
            notes.append(
                f"Over the interval, {label} mean rose ≈ {delta:.1f} °C."
            )

    mode_sequence = [w.dominant_mode for w in windows]
    if len(set(mode_sequence)) > 1:
        notes.append(
            f"Operating mode varied across windows: {' → '.join(mode_sequence)}."
        )

    return notes


def summarize_samples(
    samples: list[dict[str, Any]],
    window_minutes: float = 15.0,
) -> OperationalSummary:
    """
    Transform raw telemetry samples into operational window summaries.

    Parameters
    ----------
    samples:
        List of sample dicts (from simulate output, without ground_truth).
    window_minutes:
        Duration of each summary window in simulated minutes.
    """
    if not samples:
        return OperationalSummary(window_minutes=window_minutes, window_count=0)

    window_groups = _split_windows(samples, window_minutes)
    summaries = [summarize_window(group) for group in window_groups if group]

    return OperationalSummary(
        window_minutes=window_minutes,
        window_count=len(summaries),
        windows=summaries,
        cross_window_notes=_cross_window_notes(summaries),
    )
