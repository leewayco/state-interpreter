"""Core types and enums for the HR-7 Machine World."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable


class OperatingMode(str, Enum):
    PRE_LUBE = "PreLube"
    STARTUP = "Startup"
    WARMUP = "Warmup"
    NOMINAL = "Nominal"
    HIGH_LOAD = "HighLoad"
    ECONOMY = "Economy"
    COOLDOWN = "Cooldown"
    SHUTDOWN = "Shutdown"


class SensorFault(str, Enum):
    NONE = "none"
    STUCK = "stuck"
    DRIFT = "drift"
    SPIKE = "spike"
    DEAD = "dead"


@dataclass
class ScenarioEvent:
    """Timed event injected by a scenario profile."""

    time_s: float
    event_type: str
    params: dict[str, Any] = field(default_factory=dict)


@dataclass
class Scenario:
    """External inputs and degradation events for a simulation run."""

    name: str
    duration_s: float
    loop_demand_fn: Callable[[float], float]
    stop_requested_at: float | None = None
    initial_state_overrides: dict[str, Any] = field(default_factory=dict)
    events: list[ScenarioEvent] = field(default_factory=list)
    skip_startup: bool = False
    sensor_faults: dict[str, SensorFault] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)

    @staticmethod
    def constant_demand(name: str, demand: float, duration_s: float) -> Scenario:
        return Scenario(
            name=name,
            duration_s=duration_s,
            loop_demand_fn=lambda _t: demand,
        )
