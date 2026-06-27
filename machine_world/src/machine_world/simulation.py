"""HR-7 Machine World simulator."""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from typing import Iterator

import numpy as np

from machine_world.definition import MachineDefinition, load_definition
from machine_world.physics.engine import tick
from machine_world.scenarios import SCENARIOS
from machine_world.sensors.hr7_sensors import HR7SensorSuite
from machine_world.state import MachineState
from machine_world.telemetry import TelemetrySample, format_timestamp
from machine_world.types import OperatingMode, Scenario, ScenarioEvent


class HR7Simulator:
    """Reproducible Machine World simulation for the KORVEX HR-7."""

    def __init__(
        self,
        seed: int = 42,
        definition: MachineDefinition | None = None,
        scenario: Scenario | None = None,
    ) -> None:
        self.definition = definition or load_definition()
        self.scenario = scenario or SCENARIOS["nominal"]()
        self.rng = np.random.default_rng(seed)
        self.sensors = HR7SensorSuite.from_definition(self.definition)
        if self.scenario.sensor_faults:
            self.sensors.apply_faults(self.scenario.sensor_faults)
        self.state = self._initial_state()
        self._pending_events: list[ScenarioEvent] = deepcopy(self.scenario.events)
        self._start_time = datetime.now(timezone.utc)

    def _initial_state(self) -> MachineState:
        state = MachineState()
        overrides = self.scenario.initial_state_overrides
        for key, value in overrides.items():
            if key == "operating_mode":
                state.operating_mode = OperatingMode(value)
            elif hasattr(state, key):
                setattr(state, key, value)
        return state

    @property
    def dt(self) -> float:
        return float(self.definition.simulation["tick_seconds"])

    def step(self) -> TelemetrySample:
        """Advance one tick and return telemetry sample."""
        tick(
            self.state,
            self.definition,
            self.scenario,
            self._pending_events,
            self.dt,
        )
        readings = self.sensors.read_telemetry(self.state, self.dt, self.rng)
        return TelemetrySample(
            timestamp=format_timestamp(self._start_time, self.state.sim_time_s),
            mode=self.state.operating_mode.value,
            recycle_active=self.state.recycle_active,
            telemetry=readings,
            ground_truth=self.state.ground_truth_dict(),
        )

    def run(self, sample_interval: int = 1) -> list[TelemetrySample]:
        """Run full scenario, sampling every N ticks."""
        samples: list[TelemetrySample] = []
        total_ticks = int(self.scenario.duration_s / self.dt)
        for i in range(total_ticks):
            sample = self.step()
            if i % sample_interval == 0:
                samples.append(sample)
        return samples

    def run_stream(self, sample_interval: int = 1) -> Iterator[TelemetrySample]:
        """Stream telemetry samples."""
        total_ticks = int(self.scenario.duration_s / self.dt)
        for i in range(total_ticks):
            sample = self.step()
            if i % sample_interval == 0:
                yield sample
