"""Types for operational window summaries."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Literal

Trend = Literal["rising", "falling", "stable", "oscillating"]


@dataclass
class ChannelSummary:
    """Aggregated statistics for one sensor channel in a window."""

    mean: float
    min: float
    max: float
    std: float
    first: float
    last: float
    delta: float
    trend: Trend
    unit_hint: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ModeTransition:
    from_mode: str
    to_mode: str
    at: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class WindowSummary:
    """Operational summary for one time window — suitable for LLM input."""

    window_start: str
    window_end: str
    duration_minutes: float
    sample_count: int
    dominant_mode: str
    recycle_active_fraction: float
    mode_transitions: list[ModeTransition] = field(default_factory=list)
    channels: dict[str, ChannelSummary] = field(default_factory=dict)
    notable_events: list[str] = field(default_factory=list)
    coordination_notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "window_start": self.window_start,
            "window_end": self.window_end,
            "duration_minutes": self.duration_minutes,
            "sample_count": self.sample_count,
            "operational_context": {
                "dominant_mode": self.dominant_mode,
                "recycle_active_fraction": round(self.recycle_active_fraction, 3),
                "mode_transitions": [t.to_dict() for t in self.mode_transitions],
            },
            "channels": {k: v.to_dict() for k, v in self.channels.items()},
            "notable_events": self.notable_events,
            "coordination_notes": self.coordination_notes,
        }


@dataclass
class OperationalSummary:
    """Full summarization result over all windows."""

    window_minutes: float
    window_count: int
    windows: list[WindowSummary] = field(default_factory=list)
    cross_window_notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "window_minutes": self.window_minutes,
            "window_count": self.window_count,
            "windows": [w.to_dict() for w in self.windows],
            "cross_window_notes": self.cross_window_notes,
        }
