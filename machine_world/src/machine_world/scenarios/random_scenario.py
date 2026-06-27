"""Stochastic scenario — volatile demand, random faults, optional sensor failures."""

from __future__ import annotations

from typing import Any, Callable

import numpy as np

from machine_world.types import Scenario, ScenarioEvent, SensorFault

FAULT_SPECS: list[tuple[str, Callable[[np.random.Generator], dict[str, Any]]]] = [
    ("seal_leak", lambda r: {"differential_kpa": float(r.uniform(8, 22))}),
    ("coolant_restriction", lambda r: {"efficiency": float(r.uniform(0.45, 0.82))}),
    ("igv_actuator_fault", lambda r: {"health": float(r.uniform(0.25, 0.65))}),
    (
        "bearing_wear_inject",
        lambda r: {
            "de": float(r.uniform(0.15, 0.45)),
            "nde": float(r.uniform(0.0, 0.25)),
        },
    ),
    ("coupling_misalignment", lambda r: {"level": float(r.uniform(0.12, 0.38))}),
    ("accelerate_fouling", lambda r: {"amount": float(r.uniform(0.04, 0.14))}),
]

SENSOR_FAULT_POOL = [
    SensorFault.STUCK,
    SensorFault.DRIFT,
    SensorFault.SPIKE,
    SensorFault.DEAD,
]

SENSOR_FAULT_CHANNELS = [
    "T_d",
    "T_brg",
    "V_x",
    "P_d",
    "IGV_act",
    "Q_c",
]


def _make_volatile_demand(
    rng: np.random.Generator,
    volatility: float,
    base: float,
    step_interval_s: float = 600.0,
) -> Callable[[float], float]:
    """Random-walk loop demand, stepped every N simulated seconds."""
    demand = base
    last_step_t = -step_interval_s

    def demand_fn(t: float) -> float:
        nonlocal demand, last_step_t
        if t - last_step_t >= step_interval_s:
            demand = float(np.clip(demand + rng.normal(0.0, volatility), 0.25, 0.95))
            last_step_t = t
        return demand

    return demand_fn


def _generate_fault_events(
    rng: np.random.Generator,
    duration_s: float,
    fault_rate: float,
    maintenance_rate: float,
) -> list[ScenarioEvent]:
    """Pre-generate stochastic fault events (reproducible from seed)."""
    events: list[ScenarioEvent] = []
    hours = duration_s / 3600.0

    for hour_idx in range(int(hours) + 1):
        hour_start = hour_idx * 3600.0
        if hour_start >= duration_s:
            break

        if rng.random() < fault_rate:
            t = hour_start + float(rng.uniform(0, min(3600.0, duration_s - hour_start)))
            spec_idx = int(rng.integers(0, len(FAULT_SPECS)))
            event_type, params_fn = FAULT_SPECS[spec_idx]
            events.append(
                ScenarioEvent(time_s=t, event_type=event_type, params=params_fn(rng))
            )

        if maintenance_rate > 0 and rng.random() < maintenance_rate:
            t = hour_start + float(rng.uniform(0, min(3600.0, duration_s - hour_start)))
            events.append(
                ScenarioEvent(
                    time_s=t,
                    event_type="maintenance",
                    params={
                        "fouling_uniform": float(rng.uniform(0.0, 0.08)),
                        "oil_quality": float(rng.uniform(0.85, 1.0)),
                        "cooldown_h": 12.0,
                    },
                )
            )

    events.sort(key=lambda e: e.time_s)
    return events


def _random_initial_state(rng: np.random.Generator) -> dict[str, Any]:
    """Optional partial degradation at t=0."""
    return {
        "operating_mode": "Nominal",
        "shaft_speed_rpm": 11400,
        "igv_actual_pct": float(rng.uniform(52, 64)),
        "igv_cmd_pct": float(rng.uniform(52, 64)),
        "discharge_pressure_kpa": 620,
        "discharge_thermal_mass": float(rng.uniform(115, 125)),
        "discharge_temperature_c": float(rng.uniform(115, 125)),
        "oil_temperature_c": float(rng.uniform(48, 55)),
        "bearing_temp_de_c": float(rng.uniform(78, 90)),
        "bearing_temp_nde_c": float(rng.uniform(76, 88)),
        "lube_pressure_bar": float(rng.uniform(2.2, 2.5)),
        "fouling_uniform": float(rng.uniform(0.0, 0.15)),
        "fouling_imbalance": float(rng.uniform(0.0, 0.08)),
        "oil_quality": float(rng.uniform(0.75, 1.0)),
        "bearing_wear_de": float(rng.uniform(0.0, 0.12)),
        "bearing_wear_nde": float(rng.uniform(0.0, 0.12)),
        "cooling_efficiency": float(rng.uniform(0.85, 1.0)),
        "seal_differential_kpa": float(rng.uniform(22, 34)),
        "igv_actuator_health": float(rng.uniform(0.75, 1.0)),
    }


def _generate_sensor_faults(
    rng: np.random.Generator,
    sensor_fault_rate: float,
) -> dict[str, SensorFault]:
    """Assign independent instrument faults to a subset of channels."""
    faults: dict[str, SensorFault] = {}
    for channel in SENSOR_FAULT_CHANNELS:
        if rng.random() < sensor_fault_rate:
            faults[channel] = SENSOR_FAULT_POOL[int(rng.integers(0, len(SENSOR_FAULT_POOL)))]
    return faults


def build_random_scenario(
    hours: float = 24.0,
    seed: int = 42,
    fault_rate: float = 0.12,
    demand_volatility: float = 0.10,
    demand_base: float = 0.68,
    random_initial_state: bool = True,
    sensor_fault_rate: float = 0.08,
    maintenance_rate: float = 0.02,
) -> Scenario:
    """
    Build a reproducible stochastic scenario.

    fault_rate: probability per simulated hour of a random fault event.
    demand_volatility: std dev of loop demand random walk steps.
    sensor_fault_rate: probability per channel of an independent sensor fault.
    maintenance_rate: probability per simulated hour of a maintenance reset event.
    """
    rng = np.random.default_rng(seed)
    duration_s = hours * 3600.0

    events = _generate_fault_events(rng, duration_s, fault_rate, maintenance_rate)
    sensor_faults = _generate_sensor_faults(rng, sensor_fault_rate)

    if random_initial_state:
        initial = _random_initial_state(rng)
    else:
        initial = {
            "operating_mode": "Nominal",
            "shaft_speed_rpm": 11400,
            "igv_actual_pct": 58,
            "igv_cmd_pct": 58,
            "discharge_pressure_kpa": 620,
            "discharge_thermal_mass": 121,
            "discharge_temperature_c": 121,
            "oil_temperature_c": 51,
            "bearing_temp_de_c": 84,
            "bearing_temp_nde_c": 82,
            "lube_pressure_bar": 2.4,
        }

    return Scenario(
        name="random",
        duration_s=duration_s,
        loop_demand_fn=_make_volatile_demand(rng, demand_volatility, demand_base),
        skip_startup=True,
        initial_state_overrides=initial,
        events=events,
        sensor_faults=sensor_faults,
        metadata={
            "seed": seed,
            "fault_rate": fault_rate,
            "demand_volatility": demand_volatility,
            "demand_base": demand_base,
            "sensor_fault_rate": sensor_fault_rate,
            "maintenance_rate": maintenance_rate,
            "event_count": len(events),
            "sensor_fault_channels": list(sensor_faults.keys()),
        },
    )
