"""Detect operational events and coordination patterns within a window."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from window_summarizer.types import ModeTransition


def _parse_ts(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def detect_mode_transitions(samples: list[dict[str, Any]]) -> list[ModeTransition]:
    transitions: list[ModeTransition] = []
    for i in range(1, len(samples)):
        prev_mode = samples[i - 1]["mode"]
        curr_mode = samples[i]["mode"]
        if curr_mode != prev_mode:
            transitions.append(
                ModeTransition(
                    from_mode=prev_mode,
                    to_mode=curr_mode,
                    at=samples[i]["timestamp"],
                )
            )
    return transitions


def detect_notable_events(samples: list[dict[str, Any]]) -> list[str]:
    """Heuristic events aligned with manual Sections 4 and 6."""
    events: list[str] = []
    if len(samples) < 2:
        return events

    for i in range(1, len(samples)):
        prev = samples[i - 1]
        curr = samples[i]
        pt = prev["telemetry"]
        ct = curr["telemetry"]
        ts = curr["timestamp"]

        if not prev.get("recycle_active") and curr.get("recycle_active"):
            rv = ct.get("RV", 0)
            events.append(
                f"Recycle became active at {ts} (RV ≈ {rv:.0f} %); "
                "expect warm suction if sustained."
            )
        elif prev.get("recycle_active") and not curr.get("recycle_active"):
            events.append(f"Recycle deactivated at {ts}.")

        igv_gap = abs(ct.get("IGV_cmd", 0) - ct.get("IGV_act", 0))
        prev_gap = abs(pt.get("IGV_cmd", 0) - pt.get("IGV_act", 0))
        if igv_gap > 5.0 and prev_gap <= 5.0:
            events.append(
                f"IGV command/actual divergence opened at {ts} "
                f"(gap ≈ {igv_gap:.1f} %)."
            )

    return _dedupe(events)


def detect_coordination_notes(samples: list[dict[str, Any]]) -> list[str]:
    """
    Multi-channel patterns from manual Section 5.
    Uses window-level first/last values.
    """
    notes: list[str] = []
    if len(samples) < 2:
        return notes

    first = samples[0]["telemetry"]
    last = samples[-1]["telemetry"]

    def delta(key: str) -> float:
        return last.get(key, 0) - first.get(key, 0)

    d_igv = delta("IGV_act")
    d_i = delta("I")
    d_td = delta("T_d")
    d_toil = delta("T_oil")
    d_tbrg = delta("T_brg")
    d_v = (delta("V_x") + delta("V_y")) / 2.0
    d_ps = delta("P_s")
    d_pd = delta("P_d")

    if d_igv > 3 and d_i > 5:
        notes.append(
            "IGV opening and current rose together — consistent with increasing load."
        )
    elif d_igv > 3 and abs(d_i) < 3:
        notes.append(
            "IGV opened but current did not follow — load story may be incomplete."
        )

    if d_tbrg > 3 and abs(d_toil) < 1.0:
        notes.append(
            "Bearing temperature rose while oil-supply temperature stayed flat — "
            "heat may be generated locally at the bearing."
        )
    elif d_toil > 2 and d_tbrg > 2:
        notes.append(
            "Oil-supply and bearing temperatures rose together — upstream thermal "
            "cause (cooling or oil condition) is plausible."
        )

    if d_td > 5 and abs(d_toil) < 1 and abs(d_tbrg) < 1 and abs(d_i) < 3:
        notes.append(
            "Discharge temperature moved without matching thermal or load channels — "
            "single-channel change; instrument fault is a live hypothesis."
        )

    if d_v > 0.5 and abs(d_pd) < 5 and abs(d_i) < 5:
        notes.append(
            "Vibration increased with process channels relatively calm — "
            "check balance, bearing, or coupling before process-side faults."
        )

    if abs(d_pd) < 3 and d_igv > 5:
        notes.append(
            "Discharge pressure held while IGV effort increased — "
            "controller working harder to maintain setpoint."
        )

    if d_ps < -2 and d_igv > 3:
        notes.append(
            "Suction pressure fell and IGV opened — thinner suction vapor may "
            "explain extra controller effort without mechanical fault."
        )

    recycle_frac = sum(1 for s in samples if s.get("recycle_active")) / len(samples)
    if recycle_frac > 0.3 and delta("T_s") > 2:
        notes.append(
            "Sustained recycle with rising suction temperature — turndown or "
            "anti-surge operation; distinguish from surge fault using oscillation."
        )

    return notes


def _dedupe(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out
