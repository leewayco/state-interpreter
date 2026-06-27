"""Operating mode FSM and physics tick orchestration."""

from __future__ import annotations

from machine_world.definition import MachineDefinition
from machine_world.physics.aerodynamics import update_aerodynamics
from machine_world.physics.controller import update_controller
from machine_world.physics.cooling import update_cooling
from machine_world.physics.degradation import update_degradation
from machine_world.physics.drive import update_drive
from machine_world.physics.hydraulics import update_hydraulics
from machine_world.physics.lubrication import update_lubrication
from machine_world.physics.plant_loop import update_plant_loop
from machine_world.physics.rotor import update_rotor
from machine_world.state import MachineState
from machine_world.types import OperatingMode, Scenario, ScenarioEvent


def _update_mode_fsm(state: MachineState, scenario: Scenario, definition: MachineDefinition) -> None:
    """Transition operating modes per manual Section 4."""
    nom = definition.nominals
    mode = state.operating_mode

    if scenario.stop_requested_at is not None and state.sim_time_s >= scenario.stop_requested_at:
        if mode not in (OperatingMode.COOLDOWN, OperatingMode.SHUTDOWN):
            state.operating_mode = OperatingMode.COOLDOWN

    if mode == OperatingMode.PRE_LUBE:
        if state.lube_pressure_bar >= definition.lubrication["base_oil_pressure_bar"] * 0.9:
            if scenario.skip_startup:
                state.operating_mode = OperatingMode.NOMINAL
                state.shaft_speed_rpm = nom["shaft_speed_rpm"]
                state.igv_actual_pct = nom["igv_position_pct"]
                state.igv_cmd_pct = nom["igv_position_pct"]
            else:
                state.operating_mode = OperatingMode.STARTUP
    elif mode == OperatingMode.STARTUP:
        if state.shaft_speed_rpm >= nom["shaft_speed_rpm"] * 0.95:
            state.operating_mode = OperatingMode.WARMUP
    elif mode == OperatingMode.WARMUP:
        thermal_settled = (
            abs(state.discharge_temperature_c - nom["discharge_temperature_c"]) < 15.0
            and state.sim_time_s > 300
        )
        if thermal_settled or state.sim_time_s > 900:
            state.operating_mode = _demand_mode(state)
    elif mode in (OperatingMode.NOMINAL, OperatingMode.HIGH_LOAD, OperatingMode.ECONOMY):
        state.operating_mode = _demand_mode(state)
    elif mode == OperatingMode.COOLDOWN:
        if state.shaft_speed_rpm < 50:
            state.operating_mode = OperatingMode.SHUTDOWN


def _demand_mode(state: MachineState) -> OperatingMode:
    if state.loop_demand >= 0.85:
        return OperatingMode.HIGH_LOAD
    if state.loop_demand <= 0.45:
        return OperatingMode.ECONOMY
    return OperatingMode.NOMINAL


def tick(
    state: MachineState,
    definition: MachineDefinition,
    scenario: Scenario,
    pending_events: list[ScenarioEvent],
    dt: float,
) -> None:
    """Advance simulation by one tick following causal order from RFC-002."""
    state.sim_time_s += dt

    update_plant_loop(state, scenario, definition)
    update_degradation(state, definition, dt, pending_events)
    _update_mode_fsm(state, scenario, definition)
    update_controller(state, definition, dt)
    update_hydraulics(state, definition, dt)
    update_drive(state, definition, dt)
    update_aerodynamics(state, definition, dt)
    update_rotor(state, definition, dt)
    update_lubrication(state, definition, dt)
    update_cooling(state, definition, dt)
