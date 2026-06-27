"""External plant loop — suction conditions and loop demand."""

from __future__ import annotations

from machine_world.definition import MachineDefinition
from machine_world.state import MachineState
from machine_world.types import Scenario


def update_plant_loop(
    state: MachineState,
    scenario: Scenario,
    definition: MachineDefinition,
) -> None:
    """Update external inputs from scenario profile."""
    nom = definition.nominals
    state.loop_demand = max(0.0, min(1.0, scenario.loop_demand_fn(state.sim_time_s)))

    # Suction pressure slightly follows demand (upstream loop variation)
    base_ps = nom["suction_pressure_kpa"]
    state.suction_pressure_kpa = base_ps - 2.0 * (1.0 - state.loop_demand)

    # Recycle warms suction when active (manual 5.9)
    recycle_warmth = 0.0
    if state.recycle_active and state.rv_position_pct > 5.0:
        recycle_fraction = state.rv_position_pct / 100.0
        td = state.discharge_thermal_mass
        recycle_warmth = recycle_fraction * max(0.0, td - state.suction_temperature_c) * 0.15

    base_ts = nom["suction_temperature_c"]
    state.suction_temperature_c = base_ts + recycle_warmth

    # Coolant supply from ambient + scenario drift
    ambient = definition.cooling["ambient_supply_temp_c"]
    state.coolant_supply_temp_c = ambient + 0.5 * (1.0 - state.cooling_efficiency)
