"""Degradation engine — slow wear, contamination, cascades (manual 7.1–7.10)."""

from __future__ import annotations

from machine_world.definition import MachineDefinition
from machine_world.state import MachineState
from machine_world.types import OperatingMode, ScenarioEvent


def _apply_event(state: MachineState, event: ScenarioEvent) -> None:
    params = event.params
    etype = event.event_type

    if etype == "maintenance":
        state.fouling_uniform = params.get("fouling_uniform", 0.0)
        state.fouling_imbalance = params.get("fouling_imbalance", 0.0)
        state.oil_quality = params.get("oil_quality", 1.0)
        state.oil_contamination = params.get("oil_contamination", 0.0)
        state.filter_loading = params.get("filter_loading", 0.0)
        state.bearing_wear_de = params.get("bearing_wear_de", state.bearing_wear_de)
        state.bearing_wear_nde = params.get("bearing_wear_nde", state.bearing_wear_nde)
        state.seal_differential_kpa = params.get("seal_differential_kpa", 34.0)
        state.igv_actuator_health = params.get("igv_actuator_health", 1.0)
        state.cooling_efficiency = params.get("cooling_efficiency", 1.0)
        state.maintenance_cooldown_h = params.get("cooldown_h", 24.0)
        state.hours_since_last_service = 0.0
    elif etype == "coolant_restriction":
        state.cooling_efficiency = params.get("efficiency", 0.6)
    elif etype == "seal_leak":
        state.seal_differential_kpa = params.get("differential_kpa", 15.0)
    elif etype == "igv_actuator_fault":
        state.igv_actuator_health = params.get("health", 0.5)
    elif etype == "bearing_wear_inject":
        state.bearing_wear_de = params.get("de", state.bearing_wear_de)
        state.bearing_wear_nde = params.get("nde", state.bearing_wear_nde)
    elif etype == "coupling_misalignment":
        state.coupling_misalignment = params.get("level", 0.3)
    elif etype == "accelerate_fouling":
        state.fouling_uniform = min(1.0, state.fouling_uniform + params.get("amount", 0.1))


def update_degradation(
    state: MachineState,
    definition: MachineDefinition,
    dt: float,
    pending_events: list[ScenarioEvent],
) -> None:
    """Evolve degradation variables and apply timed scenario events."""
    deg = definition.degradation
    cascades = definition.cascades
    seconds_per_hour = definition.simulation["seconds_per_hour"]
    dt_hours = dt / seconds_per_hour

    remaining: list[ScenarioEvent] = []
    for event in pending_events:
        if event.time_s <= state.sim_time_s:
            _apply_event(state, event)
        else:
            remaining.append(event)
    pending_events[:] = remaining

    running = state.operating_mode not in (
        OperatingMode.PRE_LUBE,
        OperatingMode.SHUTDOWN,
    ) and state.shaft_speed_rpm > 500

    if not running:
        return

    state.fouling_uniform = min(
        1.0, state.fouling_uniform + deg["fouling_uniform_per_hour"] * dt_hours
    )
    state.fouling_imbalance = min(
        1.0,
        state.fouling_imbalance
        + deg["fouling_uniform_per_hour"] * deg["fouling_imbalance_ratio"] * dt_hours,
    )
    state.oil_quality = max(
        0.0, state.oil_quality - deg["oil_quality_loss_per_hour"] * dt_hours
    )
    state.filter_loading = min(
        1.0, state.filter_loading + deg["filter_loading_per_hour"] * dt_hours
    )
    state.bearing_wear_de = min(
        1.0, state.bearing_wear_de + deg["bearing_wear_per_hour"] * dt_hours
    )
    state.bearing_wear_nde = min(
        1.0, state.bearing_wear_nde + deg["bearing_wear_per_hour"] * dt_hours
    )
    state.thrust_bearing_wear = min(
        1.0, state.thrust_bearing_wear + deg["thrust_wear_per_hour"] * dt_hours
    )
    state.pump_wear = min(1.0, state.pump_wear + deg["pump_wear_per_hour"] * dt_hours)

    if state.seal_differential_kpa > 5.0:
        state.seal_differential_kpa -= deg["seal_leak_rate_per_hour"] * dt_hours * 10.0

    if state.maintenance_cooldown_h > 0:
        state.maintenance_cooldown_h -= dt_hours
        state.oil_quality = min(1.0, state.oil_quality + 0.001 * dt_hours * 10)

    state.oil_contamination = max(0.0, state.oil_contamination - 0.002 * dt_hours)

    state.hours_since_last_service += dt_hours

    if state.fouling_imbalance > 0.3:
        state.bearing_wear_de += cascades["fouling_to_bearing"] * state.fouling_imbalance * dt_hours
        state.bearing_wear_nde += cascades["fouling_to_bearing"] * state.fouling_imbalance * dt_hours

    if state.seal_differential_kpa < 25.0:
        ingress = (25.0 - state.seal_differential_kpa) / 25.0
        state.oil_contamination = min(
            1.0,
            state.oil_contamination + cascades["seal_to_contamination"] * ingress * dt_hours * 0.01,
        )

    if state.oil_contamination > 0.01:
        state.oil_quality = max(
            0.0,
            state.oil_quality
            - cascades["contamination_to_oil_quality"] * state.oil_contamination * dt_hours,
        )

    if state.cooling_efficiency < 0.9:
        aging_boost = (0.9 - state.cooling_efficiency) * cascades["cooling_to_oil_aging"]
        state.oil_quality = max(0.0, state.oil_quality - aging_boost * dt_hours)

    if state.oil_quality < 0.7:
        state.surge_margin = max(
            0.0,
            state.surge_margin
            - cascades["lube_to_surge_sensitivity"] * (0.7 - state.oil_quality) * dt_hours,
        )
