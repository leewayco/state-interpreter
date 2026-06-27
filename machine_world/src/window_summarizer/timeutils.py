"""Time parsing helpers."""

from __future__ import annotations

from datetime import datetime


def parse_ts(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))
