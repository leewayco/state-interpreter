"""Drive unit — VFD speed and motor current."""

from __future__ import annotations

import math

from machine_world.definition import MachineDefinition
from machine_world.state import MachineState
from machine_world.types import OperatingMode


def _first_order(current: float, target: float, tau: float, dt: float) -> float:
    if tau <= 0:
        return target
    alpha = 1.0 - pow(2.718281828, -dt / tau)
    return current + alpha * (target - current)


def update_drive(state: MachineState, definition: MachineDefinition, dt: float) -> None:
    """Shaft speed tracks command; current follows aerodynamic and mechanical load."""
    act = definition.actuators
    nom = definition.nominals
    mode = state.operating_mode

    if mode in (OperatingMode.PRE_LUBE, OperatingMode.SHUTDOWN):
        state.shaft_speed_rpm = _first_order(state.shaft_speed_rpm, 0.0, act["speed_tau_s"], dt)
        state.drive_current_a = _first_order(state.drive_current_a, 0.0, act["drive_current_tau_s"], dt)
        return

    state.shaft_speed_rpm = _first_order(
        state.shaft_speed_rpm, state.speed_cmd_rpm, act["speed_tau_s"], dt
    )

    speed_norm = state.shaft_speed_rpm / nom["shaft_speed_rpm"] if nom["shaft_speed_rpm"] else 0.0

    # Calibrated load model — Case A target ~235 A at nominal
    base_load = 0.62 + 0.53 * state.loop_demand * speed_norm
    fouling_load = state.fouling_uniform * 0.22
    mech_drag = (
        state.bearing_wear_de * 0.08
        + state.bearing_wear_nde * 0.08
        + state.coupling_misalignment * 0.1
        + state.rotor_imbalance * 0.05
    )

    target_current = nom["drive_current_a"] * (base_load + fouling_load + mech_drag)

    if mode == OperatingMode.STARTUP:
        target_current *= 1.5

    if state.surge_amplitude > 0.01:
        oscillation = state.surge_amplitude * 15.0 * math.sin(state.surge_oscillation_phase)
        target_current += oscillation

    state.drive_current_a = _first_order(
        state.drive_current_a,
        max(0.0, target_current),
        act["drive_current_tau_s"],
        dt,
    )
