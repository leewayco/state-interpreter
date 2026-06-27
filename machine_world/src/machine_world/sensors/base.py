"""Sensor base classes — Layer 4."""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from machine_world.types import SensorFault


@dataclass
class SensorChannel:
    """Single instrument with noise, latency and optional fault."""

    name: str
    noise_std: float = 0.0
    latency_tau_s: float = 1.0
    calibration_offset: float = 0.0
    drift_rate: float = 0.0
    fault: SensorFault = SensorFault.NONE
    _filtered: float = 0.0
    _drift_accum: float = 0.0
    _stuck_value: float | None = None

    def observe(self, true_value: float, dt: float, rng: np.random.Generator) -> float:
        if self.fault == SensorFault.DEAD:
            return 0.0

        if self.fault == SensorFault.STUCK:
            if self._stuck_value is None:
                self._stuck_value = true_value
            measured = self._stuck_value
        else:
            measured = true_value

        if self.fault == SensorFault.DRIFT:
            self._drift_accum += self.drift_rate * dt

        if self.noise_std > 0 and self.fault != SensorFault.STUCK:
            measured += rng.normal(0.0, self.noise_std)

        if self.fault == SensorFault.SPIKE and rng.random() < 0.001:
            measured += rng.normal(0.0, self.noise_std * 20.0)

        measured += self.calibration_offset + self._drift_accum

        if self.latency_tau_s > 0 and dt > 0:
            alpha = 1.0 - math.exp(-dt / self.latency_tau_s)
            if self._filtered == 0.0 and self.name not in ("IGV_cmd",):
                self._filtered = measured
            self._filtered += alpha * (measured - self._filtered)
            measured = self._filtered

        return measured
