"""Persistent event detection within a window."""

from __future__ import annotations

from typing import Any

from window_summarizer.timeutils import parse_ts

IGV_DIVERGENCE_THRESHOLD_PCT = 5.0
RV_ACTIVE_THRESHOLD_PCT = 5.0


def _duration_minutes(samples: list[dict[str, Any]]) -> float:
    if len(samples) < 2:
        return 0.0
    start = parse_ts(samples[0]["timestamp"])
    end = parse_ts(samples[-1]["timestamp"])
    return max(0.0, (end - start).total_seconds() / 60.0)


def _igv_gaps(samples: list[dict[str, Any]]) -> list[float]:
    gaps = []
    for s in samples:
        t = s["telemetry"]
        gaps.append(abs(t.get("IGV_cmd", 0) - t.get("IGV_act", 0)))
    return gaps


def summarize_igv_divergence(samples: list[dict[str, Any]]) -> dict[str, Any]:
    gaps = _igv_gaps(samples)
    if not gaps:
        return {"active": False}

    active_samples = [g for g in gaps if g > IGV_DIVERGENCE_THRESHOLD_PCT]
    active = len(active_samples) > 0
    if not active:
        return {"active": False}

    duration = _duration_minutes(samples)
    active_fraction = len(active_samples) / len(gaps)
    active_duration = duration * active_fraction

    first_idx = next(i for i, g in enumerate(gaps) if g > IGV_DIVERGENCE_THRESHOLD_PCT)
    reopened = False
    in_gap = False
    segments = 0
    for g in gaps:
        if g > IGV_DIVERGENCE_THRESHOLD_PCT:
            if not in_gap:
                segments += 1
                in_gap = True
        else:
            in_gap = False
    reopened = segments > 1

    status = "persistent" if active_fraction >= 0.5 else "transient"

    return {
        "active": True,
        "duration_minutes": round(active_duration, 2),
        "active_fraction": round(active_fraction, 3),
        "average_gap_pct": round(float(sum(active_samples) / len(active_samples)), 2),
        "max_gap_pct": round(max(active_samples), 2),
        "first_detected_at": samples[first_idx]["timestamp"],
        "status": status,
        "reopened": reopened,
    }


def summarize_recycle(samples: list[dict[str, Any]]) -> dict[str, Any]:
    if not samples:
        return {"active": False}

    active_count = sum(1 for s in samples if s.get("recycle_active"))
    active_fraction = active_count / len(samples)
    if active_fraction <= 0:
        return {"active": False}

    rv_values = [s["telemetry"].get("RV", 0) for s in samples if s.get("recycle_active")]
    duration = _duration_minutes(samples)

    first_idx = next(i for i, s in enumerate(samples) if s.get("recycle_active"))
    segments = 0
    in_recycle = False
    for s in samples:
        if s.get("recycle_active"):
            if not in_recycle:
                segments += 1
                in_recycle = True
        else:
            in_recycle = False

    return {
        "active": True,
        "duration_minutes": round(duration * active_fraction, 2),
        "active_fraction": round(active_fraction, 3),
        "average_rv_pct": round(float(sum(rv_values) / len(rv_values)), 2) if rv_values else 0.0,
        "first_detected_at": samples[first_idx]["timestamp"],
        "status": "persistent" if active_fraction >= 0.5 else "transient",
        "reopened": segments > 1,
    }


def summarize_actuator_events(samples: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "igv_divergence": summarize_igv_divergence(samples),
        "recycle": summarize_recycle(samples),
    }
