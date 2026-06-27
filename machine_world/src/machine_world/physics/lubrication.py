"""Lubrication system — oil pressure, bearing heat."""

from __future__ import annotations

import math

from machine_world.definition import MachineDefinition
from machine_world.state import MachineState
from machine_world.types import OperatingMode


def update_lubrication(state: MachineState, definition: MachineDefinition, dt: float) -> None:
    """Oil pressure, bearing temperatures from friction and contamination."""
    lube = definition.lubrication
    nom = definition.nominals
    thermal = definition.thermal
    mode = state.operating_mode

    # Oil pressure from pump, filter, viscosity
    filter_drop = state.filter_loading * lube["filter_pressure_drop_max"]
    pump_drop = state.pump_wear * lube["pump_wear_pressure_drop"]
    quality_drop = (1.0 - state.oil_quality) * lube["oil_quality_pressure_factor"]

    if mode == OperatingMode.PRE_LUBE:
        target_pressure = lube["base_oil_pressure_bar"] * min(1.0, state.sim_time_s / 30.0)
    elif mode in (OperatingMode.SHUTDOWN, OperatingMode.COOLDOWN):
        target_pressure = lube["base_oil_pressure_bar"] * 0.8
    else:
        target_pressure = lube["base_oil_pressure_bar"] - filter_drop - pump_drop - quality_drop

    state.lube_pressure_bar = target_pressure

    if mode in (OperatingMode.PRE_LUBE, OperatingMode.SHUTDOWN) and state.shaft_speed_rpm < 100:
        ambient = 25.0
        state.oil_temperature_c = ambient
        state.bearing_temp_de_c = ambient
        state.bearing_temp_nde_c = ambient
        return

    speed_norm = state.shaft_speed_rpm / nom["shaft_speed_rpm"] if nom["shaft_speed_rpm"] else 0.0

    # Bearing heat generation (localized vs shared)
    base_heat = lube["bearing_heat_base_w"] * speed_norm
    de_heat = base_heat + state.bearing_wear_de * lube["bearing_wear_heat_gain"]
    nde_heat = base_heat + state.bearing_wear_nde * lube["bearing_wear_heat_gain"]

    # Oil arrives at oil_temperature_c; bearings add local heat
    oil_t = state.oil_temperature_c
    target_de = oil_t + de_heat * 0.35
    target_nde = oil_t + nde_heat * 0.35

    tau_b = thermal["bearing_tau_s"]
    alpha_b = 1.0 - math.exp(-dt / tau_b) if tau_b > 0 else 1.0
    state.bearing_temp_de_c += alpha_b * (target_de - state.bearing_temp_de_c)
    state.bearing_temp_nde_c += alpha_b * (target_nde - state.bearing_temp_nde_c)

    # Post-shutdown soak (manual 4.9)
    if mode == OperatingMode.SHUTDOWN and state.shaft_speed_rpm < 10:
        soak = 0.5 * dt / 60.0
        state.bearing_temp_de_c += soak
        state.bearing_temp_nde_c += soak
