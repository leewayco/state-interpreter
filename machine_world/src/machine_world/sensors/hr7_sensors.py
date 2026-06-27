"""HR-7 sensor suite — observes internal state, never generates values."""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from machine_world.definition import MachineDefinition
from machine_world.sensors.base import SensorChannel
from machine_world.state import MachineState
from machine_world.types import SensorFault


def _vibration_rms(state: MachineState) -> float:
    return math.sqrt(
        state.vib_sync ** 2 + state.vib_subsync ** 2 + state.vib_broadband ** 2
    )


@dataclass
class HR7SensorSuite:
    """All instrument channels for the KORVEX HR-7."""

    channels: dict[str, SensorChannel] = field(default_factory=dict)

    @classmethod
    def from_definition(cls, definition: MachineDefinition) -> HR7SensorSuite:
        noise = definition.sensors["noise"]
        latency = definition.sensors["latency_tau_s"]
        channels = {
            name: SensorChannel(name=name, noise_std=float(std), latency_tau_s=latency)
            for name, std in noise.items()
        }
        return cls(channels=channels)

    def apply_faults(self, faults: dict[str, SensorFault]) -> None:
        """Apply independent instrument fault modes to channels."""
        for name, fault in faults.items():
            if name in self.channels:
                self.channels[name].fault = fault

    def read_telemetry(
        self, state: MachineState, dt: float, rng: np.random.Generator
    ) -> dict[str, float]:
        """Convert internal state to observed sensor values."""
        v_rms = _vibration_rms(state)
        directionality = 1.0 + state.coupling_misalignment * 0.1

        true_values = {
            "N": state.shaft_speed_rpm,
            "I": state.drive_current_a,
            "P_s": state.suction_pressure_kpa,
            "P_d": state.discharge_pressure_kpa,
            "P_is": state.interstage_pressure_kpa,
            "T_s": state.suction_temperature_c,
            "T_d": state.discharge_temperature_c,
            "V_x": v_rms * directionality,
            "V_y": v_rms / max(0.5, directionality),
            "Z": state.axial_position_um,
            "P_oil": state.lube_pressure_bar,
            "T_oil": state.oil_temperature_c,
            "T_brg": max(state.bearing_temp_de_c, state.bearing_temp_nde_c),
            "Q_c": max(0.0, state.coolant_flow_lmin),
            "T_c": state.coolant_supply_temp_c,
            "IGV_cmd": max(0.0, min(100.0, state.igv_cmd_pct)),
            "IGV_act": max(0.0, min(100.0, state.igv_actual_pct)),
            "RV": max(0.0, min(100.0, state.rv_position_pct)),
            "P_seal": state.seal_differential_kpa,
        }

        return {
            key: self.channels[key].observe(value, dt, rng)
            for key, value in true_values.items()
            if key in self.channels
        }
