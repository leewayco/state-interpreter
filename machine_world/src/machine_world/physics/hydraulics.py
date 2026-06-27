"""Hydraulic actuators — IGV and recycle valve dynamics."""

from __future__ import annotations

from machine_world.definition import MachineDefinition
from machine_world.state import MachineState


def _first_order(current: float, target: float, tau: float, dt: float) -> float:
    if tau <= 0:
        return target
    alpha = 1.0 - pow(2.718281828, -dt / tau)
    return current + alpha * (target - current)


def update_hydraulics(state: MachineState, definition: MachineDefinition, dt: float) -> None:
    """IGV actual follows command with lag modulated by oil quality and actuator health."""
    act = definition.actuators
    base_lag = act["igv_lag_nominal_s"]

    oil_factor = 0.5 + 0.5 * state.oil_quality
    health = state.igv_actuator_health
    effective_lag = base_lag / max(0.2, oil_factor * health)

    tracking = health
    target_igv = state.igv_cmd_pct * tracking + state.igv_actual_pct * (1.0 - tracking) * 0.1

    state.igv_actual_pct = _first_order(
        state.igv_actual_pct, target_igv, effective_lag, dt
    )

    if health < 0.8:
        stick_offset = (1.0 - health) * 3.0
        state.igv_actual_pct = max(0.0, state.igv_actual_pct - stick_offset)

    state.rv_position_pct = _first_order(
        state.rv_position_pct, state.rv_cmd_pct, act["rv_lag_s"], dt
    )
