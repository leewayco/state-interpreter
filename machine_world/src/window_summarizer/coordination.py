"""Systematic coordination evidence patterns — not diagnoses."""

from __future__ import annotations

from typing import Any

from window_summarizer.events import summarize_actuator_events


def _delta(first: dict[str, float], last: dict[str, float], key: str) -> float:
    return last.get(key, 0) - first.get(key, 0)


def _mean_delta(samples: list[dict[str, Any]], key: str) -> float:
    if len(samples) < 2:
        return 0.0
    return samples[-1]["telemetry"].get(key, 0) - samples[0]["telemetry"].get(key, 0)


def detect_coordination_notes(samples: list[dict[str, Any]]) -> list[str]:
    """Evidence patterns only — no fault labels."""
    if len(samples) < 2:
        return []

    notes: list[str] = []
    first = samples[0]["telemetry"]
    last = samples[-1]["telemetry"]
    events = summarize_actuator_events(samples)

    igv_ev = events["igv_divergence"]
    if igv_ev.get("active"):
        notes.append(
            f"IGV command and actual diverged "
            f"(avg gap {igv_ev['average_gap_pct']:.1f} %, max {igv_ev['max_gap_pct']:.1f} %, "
            f"status {igv_ev['status']})."
        )

    d_igv = _delta(first, last, "IGV_act")
    d_igv_cmd = _delta(first, last, "IGV_cmd")
    d_i = _delta(first, last, "I")
    d_pd = _delta(first, last, "P_d")
    d_ps = _delta(first, last, "P_s")
    d_td = _delta(first, last, "T_d")
    d_toil = _delta(first, last, "T_oil")
    d_tbrg = _delta(first, last, "T_brg")
    d_vx = _delta(first, last, "V_x")
    d_vy = _delta(first, last, "V_y")
    d_v = (d_vx + d_vy) / 2.0

    if d_igv > 3 and d_i > 5:
        notes.append("IGV actual position and drive current both increased.")
    elif d_igv > 3 and abs(d_i) < 3:
        notes.append("IGV actual position increased without matching drive current increase.")

    if abs(d_pd) < 3 and (d_igv > 5 or d_igv_cmd > 5):
        notes.append(
            "Discharge pressure remained near steady while IGV effort increased."
        )

    if d_tbrg > 3 and abs(d_toil) < 1.0:
        notes.append(
            "Bearing metal temperature increased while oil-supply temperature stayed near flat."
        )
    elif d_toil > 2 and d_tbrg > 2:
        notes.append(
            "Oil-supply and bearing metal temperatures increased together."
        )

    if d_v > 0.5 and abs(d_tbrg) < 1.5:
        notes.append(
            "Radial vibration increased without matching bearing metal temperature increase."
        )

    if d_v > 0.5 and abs(d_pd) < 5 and abs(d_i) < 5:
        notes.append(
            "Radial vibration increased while discharge pressure and current remained near steady."
        )

    if d_td > 5 and abs(d_toil) < 1 and abs(d_tbrg) < 1 and abs(d_i) < 3:
        notes.append(
            "Discharge temperature shifted without corroborating change in oil temperature, "
            "bearing temperature, or drive current."
        )

    if d_ps < -2 and d_igv > 3:
        notes.append(
            "Suction pressure fell while IGV actual position increased."
        )

    recycle_ev = events["recycle"]
    if recycle_ev.get("active") and _delta(first, last, "T_s") > 2:
        notes.append(
            f"Recycle was active ({recycle_ev['active_fraction']*100:.0f}% of window) "
            "with rising suction temperature."
        )

    return _dedupe(notes)


def _dedupe(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out
