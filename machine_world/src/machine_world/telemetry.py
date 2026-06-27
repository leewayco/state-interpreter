"""Telemetry output — Layer 5."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any


@dataclass
class TelemetrySample:
    """One observable sample with optional ground truth for evaluation."""

    timestamp: str
    mode: str
    recycle_active: bool
    telemetry: dict[str, float] = field(default_factory=dict)
    ground_truth: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def format_timestamp(start: datetime, sim_time_s: float) -> str:
    return (start + timedelta(seconds=sim_time_s)).replace(tzinfo=timezone.utc).isoformat()
