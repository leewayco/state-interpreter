"""Cooling system — heat removal from oil and inter-stage."""

from __future__ import annotations

import math

from machine_world.definition import MachineDefinition
from machine_world.state import MachineState
from machine_world.types import OperatingMode


def update_cooling(state: MachineState, definition: MachineDefinition, dt: float) -> None:
    """Coolant flow and oil temperature via heat rejection."""
    cool = definition.cooling
    thermal = definition.thermal
    nom = definition.nominals
    mode = state.operating_mode

    nominal_flow = cool["nominal_flow_lmin"]
    state.coolant_flow_lmin = nominal_flow * (
        1.0 - cool["efficiency_flow_factor"] * (1.0 - state.cooling_efficiency)
    )

    if mode in (OperatingMode.PRE_LUBE, OperatingMode.SHUTDOWN) and state.shaft_speed_rpm < 100:
        return

    speed_norm = state.shaft_speed_rpm / nom["shaft_speed_rpm"] if nom["shaft_speed_rpm"] else 0.0

    heat_in = cool["heat_rejection_base"] * speed_norm + state.drive_current_a * 0.1

    flow_factor = state.coolant_flow_lmin / nominal_flow
    cool_capacity = (
        flow_factor
        * state.cooling_efficiency
        * (state.bearing_temp_de_c + state.bearing_temp_nde_c) / 2.0
        * 0.05
    )

    supply = state.coolant_supply_temp_c
    target_oil = supply + 25.0 + heat_in * 0.02 - cool_capacity * 0.01

    tau_o = thermal["oil_tau_s"]
    alpha_o = 1.0 - math.exp(-dt / tau_o) if tau_o > 0 else 1.0
    state.oil_temperature_c += alpha_o * (target_oil - state.oil_temperature_c)

    return_target = supply + heat_in * 0.005 / max(0.1, flow_factor)
    tau_c = thermal["coolant_return_tau_s"]
    alpha_c = 1.0 - math.exp(-dt / tau_c) if tau_c > 0 else 1.0
    state.coolant_return_temp_c += alpha_c * (return_target - state.coolant_return_temp_c)

    interstage_cool = cool_capacity * 0.003
    tau_i = thermal["interstage_tau_s"]
    alpha_i = 1.0 - math.exp(-dt / tau_i) if tau_i > 0 else 1.0
    state.interstage_thermal_mass -= alpha_i * interstage_cool
