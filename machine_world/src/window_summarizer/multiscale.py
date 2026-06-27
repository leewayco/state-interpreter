"""Multi-scale run-level summaries."""

from __future__ import annotations

from collections import Counter
from typing import Any

from window_summarizer.coordination import detect_coordination_notes
from window_summarizer.events import summarize_actuator_events
from window_summarizer.timeutils import parse_ts


def _dominant_mode(samples: list[dict[str, Any]]) -> str:
    counts = Counter(s["mode"] for s in samples)
    return counts.most_common(1)[0][0]


def _channel_trend_note(
    samples: list[dict[str, Any]], channel: str, label: str, threshold: float
) -> str | None:
    if len(samples) < 2:
        return None
    values = [s["telemetry"].get(channel) for s in samples if channel in s["telemetry"]]
    if len(values) < 2:
        return None
    delta = values[-1] - values[0]
    if abs(delta) >= threshold:
        direction = "increased" if delta > 0 else "decreased"
        return f"{label} {direction} over the interval (delta ≈ {delta:.2f})."
    return None


def build_run_summary(
    samples: list[dict[str, Any]],
    label: str,
) -> dict[str, Any]:
    """Aggregate evidence summary for a time span (full run, 6h, 1h)."""
    if not samples:
        return {"label": label, "sample_count": 0}

    start = samples[0]["timestamp"]
    end = samples[-1]["timestamp"]
    duration_h = (parse_ts(end) - parse_ts(start)).total_seconds() / 3600.0

    modes = [s["mode"] for s in samples]
    mode_counts = Counter(modes)
    events = summarize_actuator_events(samples)

    evidence: list[str] = []
    for note_fn_args in [
        ("V_x", "Radial vibration (X)", 0.3),
        ("IGV_act", "IGV actual position", 3.0),
        ("I", "Drive current", 8.0),
        ("T_brg", "Bearing metal temperature", 3.0),
        ("T_d", "Discharge temperature", 4.0),
    ]:
        note = _channel_trend_note(samples, *note_fn_args)
        if note:
            evidence.append(note)

    if len(set(modes)) > 1:
        sequence = " → ".join(_compress_mode_sequence(modes))
        evidence.append(f"Operating mode sequence included: {sequence}.")

    igv = events["igv_divergence"]
    if igv.get("active") and igv.get("active_fraction", 0) >= 0.3:
        evidence.append(
            f"IGV command/actual divergence present across "
            f"{igv['active_fraction']*100:.0f}% of samples (status {igv['status']})."
        )

    recycle = events["recycle"]
    if recycle.get("active") and recycle.get("active_fraction", 0) >= 0.2:
        evidence.append(
            f"Recycle active for {recycle['active_fraction']*100:.0f}% of samples."
        )

    coordination = detect_coordination_notes(samples)

    return {
        "label": label,
        "window_start": start,
        "window_end": end,
        "duration_hours": round(duration_h, 3),
        "sample_count": len(samples),
        "dominant_mode": _dominant_mode(samples),
        "mode_distribution": dict(mode_counts),
        "events": events,
        "evidence_notes": evidence + coordination,
    }


def _compress_mode_sequence(modes: list[str]) -> list[str]:
    if not modes:
        return []
    out = [modes[0]]
    for m in modes[1:]:
        if m != out[-1]:
            out.append(m)
    return out
