"""Channel statistics and trend classification."""

from __future__ import annotations

import numpy as np

from window_summarizer.types import ChannelSummary, Trend

CHANNEL_UNITS: dict[str, str] = {
    "N": "rpm",
    "I": "A",
    "P_s": "kPa abs",
    "P_d": "kPa abs",
    "P_is": "kPa abs",
    "T_s": "°C",
    "T_d": "°C",
    "V_x": "mm/s RMS",
    "V_y": "mm/s RMS",
    "Z": "µm",
    "P_oil": "bar",
    "T_oil": "°C",
    "T_brg": "°C",
    "Q_c": "L/min",
    "T_c": "°C",
    "IGV_cmd": "%",
    "IGV_act": "%",
    "RV": "%",
    "P_seal": "kPa",
}


def classify_trend(values: np.ndarray, duration_hours: float) -> Trend:
    """Qualitative trend from first/last and linear slope."""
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


def summarize_channel(name: str, values: list[float], duration_hours: float) -> ChannelSummary:
    arr = np.asarray(values, dtype=float)
    unit = CHANNEL_UNITS.get(name, "")
    return ChannelSummary(
        mean=round(float(arr.mean()), 4),
        min=round(float(arr.min()), 4),
        max=round(float(arr.max()), 4),
        std=round(float(arr.std()), 4) if len(arr) > 1 else 0.0,
        first=round(float(arr[0]), 4),
        last=round(float(arr[-1]), 4),
        delta=round(float(arr[-1] - arr[0]), 4),
        trend=classify_trend(arr, duration_hours),
        unit_hint=unit,
    )


def rate_per_hour(delta: float, duration_hours: float) -> float:
    if duration_hours <= 0:
        return 0.0
    return round(delta / duration_hours, 4)
