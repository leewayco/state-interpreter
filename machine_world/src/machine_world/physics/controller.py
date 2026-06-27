"""Regdyne controller — discharge pressure and anti-surge."""

from __future__ import annotations

from machine_world.definition import MachineDefinition
from machine_world.state import MachineState
from machine_world.types import OperatingMode


def update_controller(state: MachineState, definition: MachineDefinition, dt: float) -> None:
    """Compute speed, IGV and recycle commands from process state."""
    ctrl = definition.controller
    limits = definition.limits
    nom = definition.nominals
    mode = state.operating_mode

    if mode in (OperatingMode.PRE_LUBE, OperatingMode.SHUTDOWN):
        state.speed_cmd_rpm = 0.0
        state.igv_cmd_pct = 0.0
        state.rv_cmd_pct = 0.0
        return

    if mode == OperatingMode.STARTUP:
        ramp_progress = min(1.0, state.sim_time_s / 120.0)
        state.speed_cmd_rpm = nom["shaft_speed_rpm"] * ramp_progress
        state.igv_cmd_pct = 20.0
        state.rv_cmd_pct = 80.0
        return

    if mode == OperatingMode.COOLDOWN:
        cooldown_progress = min(1.0, max(0.0, 1.0 - state.shaft_speed_rpm / nom["shaft_speed_rpm"]))
        state.speed_cmd_rpm = nom["shaft_speed_rpm"] * (1.0 - cooldown_progress * 0.95)
        state.igv_cmd_pct = 30.0
        state.rv_cmd_pct = 60.0
        return

    if mode == OperatingMode.HIGH_LOAD:
        target_speed = nom["shaft_speed_rpm"] + 200.0
    elif mode == OperatingMode.ECONOMY:
        target_speed = nom["shaft_speed_rpm"] - 400.0
    else:
        target_speed = nom["shaft_speed_rpm"]

    error = state.discharge_pressure_setpoint_kpa - state.discharge_pressure_kpa
    state.discharge_pressure_error_integral += error * dt
    state.discharge_pressure_error_integral = max(
        -5000.0, min(5000.0, state.discharge_pressure_error_integral)
    )

    igv_trim = (
        ctrl["discharge_kp"] * error
        + ctrl["discharge_ki"] * state.discharge_pressure_error_integral
    )

    demand_igv = ctrl["igv_base_pct"] + state.loop_demand * 20.0 + igv_trim
    demand_igv += state.fouling_uniform * 35.0

    state.igv_cmd_pct = max(limits["igv_min_pct"], min(limits["igv_max_pct"], demand_igv))

    if state.igv_cmd_pct >= 95.0:
        state.speed_cmd_rpm = target_speed + ctrl["speed_trim_gain"] * 0.01 * error
    else:
        state.speed_cmd_rpm = target_speed

    state.speed_cmd_rpm = max(
        limits["speed_min_rpm"],
        min(limits["speed_max_rpm"], state.speed_cmd_rpm),
    )

    surge_threshold = definition.aerodynamics["surge_threshold"]
    margin = state.surge_margin

    if margin < surge_threshold:
        rv_open = ctrl["surge_rv_gain"] * (surge_threshold - margin)
        state.rv_cmd_pct = max(0.0, min(100.0, rv_open))
        state.recycle_active = state.rv_cmd_pct > 5.0
    elif mode == OperatingMode.WARMUP:
        state.rv_cmd_pct = 40.0
        state.recycle_active = True
    else:
        state.rv_cmd_pct = max(0.0, state.rv_cmd_pct - 5.0 * dt)
        state.recycle_active = state.rv_cmd_pct > 5.0

    if margin < surge_threshold * 0.5:
        state.surge_oscillation_phase += dt * 0.5
        state.surge_amplitude = min(1.0, state.surge_amplitude + dt * 0.1)
    else:
        state.surge_amplitude = max(0.0, state.surge_amplitude - dt * 0.05)
