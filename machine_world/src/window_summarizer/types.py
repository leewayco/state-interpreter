"""Types for investigation-oriented operational summaries."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ModeTransition:
    from_mode: str
    to_mode: str
    at: str

    def to_dict(self) -> dict[str, str]:
        return {"from_mode": self.from_mode, "to_mode": self.to_mode, "at": self.at}


@dataclass
class WindowSummary:
    """One window with facts and derived features separated."""

    window_start: str
    window_end: str
    duration_minutes: float
    sample_count: int
    dominant_mode: str
    recycle_active_fraction: float
    mode_transitions: list[ModeTransition] = field(default_factory=list)
    facts: dict[str, Any] = field(default_factory=dict)
    derived_features: dict[str, Any] = field(default_factory=dict)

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
            "facts": self.facts,
            "derived_features": self.derived_features,
        }


@dataclass
class OperationalSummary:
    """Full summarization output for LLM interpretation."""

    run_metadata: dict[str, Any] = field(default_factory=dict)
    channel_metadata: dict[str, Any] = field(default_factory=dict)
    run_summary: dict[str, Any] = field(default_factory=dict)
    summaries_1h: list[dict[str, Any]] = field(default_factory=list)
    summaries_6h: list[dict[str, Any]] = field(default_factory=list)
    windows: list[WindowSummary] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_metadata": self.run_metadata,
            "channel_metadata": self.channel_metadata,
            "run_summary": self.run_summary,
            "summaries_1h": self.summaries_1h,
            "summaries_6h": self.summaries_6h,
            "windows": [w.to_dict() for w in self.windows],
        }
