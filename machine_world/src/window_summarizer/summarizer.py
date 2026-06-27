"""Core window summarization engine — investigation-oriented output."""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from typing import Any

from window_summarizer.baseline import build_baselines_for_window
from window_summarizer.behavior import build_channel_behavior
from window_summarizer.channel_metadata import get_channel_metadata
from window_summarizer.coordination import detect_coordination_notes
from window_summarizer.events import summarize_actuator_events
from window_summarizer.metrics import summarize_channel_facts
from window_summarizer.multiscale import build_run_summary
from window_summarizer.timeutils import parse_ts
from window_summarizer.types import ModeTransition, OperationalSummary, WindowSummary


def _split_windows(
    samples: list[dict[str, Any]], window_minutes: float
) -> list[list[dict[str, Any]]]:
    if not samples:
        return []

    from datetime import timedelta

    sorted_samples = sorted(samples, key=lambda s: s["timestamp"])
    window_delta = timedelta(minutes=window_minutes)
    windows: list[list[dict[str, Any]]] = []
    current: list[dict[str, Any]] = []
    window_start: datetime | None = None

    for sample in sorted_samples:
        ts = parse_ts(sample["timestamp"])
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


def _split_fixed_hours(
    samples: list[dict[str, Any]], hours: float
) -> list[list[dict[str, Any]]]:
    return _split_windows(samples, window_minutes=hours * 60.0)


def _dominant_mode(samples: list[dict[str, Any]]) -> str:
    counts = Counter(s["mode"] for s in samples)
    return counts.most_common(1)[0][0]


def _detect_mode_transitions(samples: list[dict[str, Any]]) -> list[ModeTransition]:
    transitions: list[ModeTransition] = []
    for i in range(1, len(samples)):
        if samples[i]["mode"] != samples[i - 1]["mode"]:
            transitions.append(
                ModeTransition(
                    from_mode=samples[i - 1]["mode"],
                    to_mode=samples[i]["mode"],
                    at=samples[i]["timestamp"],
                )
            )
    return transitions


def _window_duration_hours(samples: list[dict[str, Any]]) -> float:
    if len(samples) < 2:
        return 1.0 / 3600.0
    start = parse_ts(samples[0]["timestamp"])
    end = parse_ts(samples[-1]["timestamp"])
    return max((end - start).total_seconds() / 3600.0, 1.0 / 3600.0)


def summarize_window(
    window_samples: list[dict[str, Any]],
    all_samples: list[dict[str, Any]],
    baseline_hours: tuple[float, ...] = (6.0, 24.0),
) -> WindowSummary:
    start_ts = window_samples[0]["timestamp"]
    end_ts = window_samples[-1]["timestamp"]
    duration_min = (parse_ts(end_ts) - parse_ts(start_ts)).total_seconds() / 60.0
    duration_hours = _window_duration_hours(window_samples)

    channel_names = sorted(window_samples[0]["telemetry"].keys())
    facts_channels: dict[str, Any] = {}
    derived_channels: dict[str, Any] = {}

    window_baselines = build_baselines_for_window(
        all_samples, window_samples, channel_names, baseline_hours
    )

    for name in channel_names:
        values = [s["telemetry"][name] for s in window_samples if name in s["telemetry"]]
        if not values:
            continue
        facts_channels[name] = summarize_channel_facts(name, values)

        ch_baselines = {
            horizon: window_baselines[horizon][name]
            for horizon in window_baselines
            if name in window_baselines.get(horizon, {})
        }
        derived_channels[name] = build_channel_behavior(values, duration_hours, ch_baselines or None)

    recycle_count = sum(1 for s in window_samples if s.get("recycle_active"))
    events = summarize_actuator_events(window_samples)
    coordination = detect_coordination_notes(window_samples)

    return WindowSummary(
        window_start=start_ts,
        window_end=end_ts,
        duration_minutes=round(duration_min, 2),
        sample_count=len(window_samples),
        dominant_mode=_dominant_mode(window_samples),
        recycle_active_fraction=recycle_count / len(window_samples),
        mode_transitions=_detect_mode_transitions(window_samples),
        facts={"channels": facts_channels},
        derived_features={
            "channels": derived_channels,
            "events": events,
            "coordination_notes": coordination,
        },
    )


def _run_metadata(
    samples: list[dict[str, Any]],
    window_minutes: float,
    source_metadata: dict[str, Any] | None,
) -> dict[str, Any]:
    start = parse_ts(samples[0]["timestamp"])
    end = parse_ts(samples[-1]["timestamp"])
    duration_h = (end - start).total_seconds() / 3600.0
    meta: dict[str, Any] = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_duration_hours": round(duration_h, 3),
        "window_minutes": window_minutes,
        "sample_count": len(samples),
        "first_timestamp": samples[0]["timestamp"],
        "last_timestamp": samples[-1]["timestamp"],
    }
    if source_metadata:
        for key in ("seed", "name", "fault_rate", "demand_volatility", "event_count"):
            if key in source_metadata:
                meta[key] = source_metadata[key]
    return meta


def summarize_samples(
    samples: list[dict[str, Any]],
    window_minutes: float = 15.0,
    baseline_hours: tuple[float, ...] = (6.0, 24.0),
    source_metadata: dict[str, Any] | None = None,
) -> OperationalSummary:
    """Transform raw telemetry into investigation-oriented summaries."""
    if not samples:
        return OperationalSummary(
            run_metadata={"window_minutes": window_minutes, "sample_count": 0},
            channel_metadata=get_channel_metadata(),
        )

    sorted_samples = sorted(samples, key=lambda s: s["timestamp"])
    window_groups = _split_windows(sorted_samples, window_minutes)
    windows = [
        summarize_window(group, sorted_samples, baseline_hours)
        for group in window_groups
        if group
    ]

    hourly_groups = _split_fixed_hours(sorted_samples, 1.0)
    six_hour_groups = _split_fixed_hours(sorted_samples, 6.0)

    return OperationalSummary(
        run_metadata=_run_metadata(sorted_samples, window_minutes, source_metadata),
        channel_metadata=get_channel_metadata(),
        run_summary=build_run_summary(sorted_samples, "full_run"),
        summaries_1h=[build_run_summary(g, f"1h_{i}") for i, g in enumerate(hourly_groups) if g],
        summaries_6h=[build_run_summary(g, f"6h_{i}") for i, g in enumerate(six_hour_groups) if g],
        windows=windows,
    )
