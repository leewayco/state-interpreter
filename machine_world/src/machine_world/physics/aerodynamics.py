"""Aerodynamics — compression, pressures, surge margin."""

from __future__ import annotations

import math

from machine_world.definition import MachineDefinition
from machine_world.state import MachineState
from machine_world.types import OperatingMode


def update_aerodynamics(state: MachineState, definition: MachineDefinition, dt: float) -> None:
    """Compute mass flow, pressures, efficiency and thermal work."""
    aero = definition.aerodynamics
    nom = definition.nominals
    mode = state.operating_mode

    if mode in (OperatingMode.PRE_LUBE, OperatingMode.SHUTDOWN) or state.shaft_speed_rpm < 100:
        state.mass_flow = 0.0
        state.compression_work = 0.0
        state.discharge_pressure_kpa = state.suction_pressure_kpa
        state.interstage_pressure_kpa = state.suction_pressure_kpa
        state.surge_margin = 1.0
        return

    speed_norm = state.shaft_speed_rpm / nom["shaft_speed_rpm"]
    igv_factor = 1.0 + aero["igv_flow_gain"] * state.igv_actual_pct

    density_factor = state.suction_pressure_kpa / nom["suction_pressure_kpa"]
    density_factor *= nom["suction_temperature_c"] / max(1.0, state.suction_temperature_c)

    recycle_penalty = 1.0
    if state.rv_position_pct > 5.0:
        recycle_penalty = 1.0 - aero["recycle_flow_penalty"] * (state.rv_position_pct / 100.0)

    state.mass_flow = (
        aero["base_mass_flow"]
        * pow(max(0.01, speed_norm), aero["speed_flow_exponent"])
        * igv_factor
        * density_factor
        * recycle_penalty
    )

    fouling_penalty = state.fouling_uniform * aero["fouling_efficiency_penalty"]
    state.aero_efficiency = max(0.5, aero["base_efficiency"] - fouling_penalty)

    state.stage_split = 0.5 - state.fouling_imbalance * 0.15

    base_ratio = nom["pressure_ratio"]
    fouling_ratio_penalty = state.fouling_uniform * 0.15
    effective_ratio = base_ratio * (1.0 - fouling_ratio_penalty)
    state.pressure_ratio = effective_ratio * (0.92 + 0.08 * state.loop_demand)

    pd = state.suction_pressure_kpa * state.pressure_ratio

    if state.surge_amplitude > 0.01:
        pd += state.surge_amplitude * 20.0 * math.sin(state.surge_oscillation_phase)

    state.discharge_pressure_kpa = pd

    delta_p = state.discharge_pressure_kpa - state.suction_pressure_kpa
    state.interstage_pressure_kpa = state.suction_pressure_kpa + delta_p * state.stage_split

    state.compression_work = (
        state.mass_flow * state.pressure_ratio / max(0.5, state.aero_efficiency) * 0.3
    )

    stable_flow = speed_norm * igv_factor * 0.8
    state.surge_margin = max(
        0.0,
        min(1.0, (state.mass_flow - aero["surge_threshold"]) / max(0.01, stable_flow)),
    )

    ts = state.suction_temperature_c
    inefficiency_heat = (1.0 - state.aero_efficiency) * aero["compression_heat_factor"]
    load_heat = state.compression_work * 30.0
    target_td = ts + inefficiency_heat + load_heat

    tau = definition.thermal["discharge_tau_s"]
    alpha = 1.0 - math.exp(-dt / tau) if tau > 0 else 1.0
    state.discharge_thermal_mass = state.discharge_thermal_mass + alpha * (
        target_td - state.discharge_thermal_mass
    )
    state.discharge_temperature_c = state.discharge_thermal_mass
