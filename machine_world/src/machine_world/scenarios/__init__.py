"""Predefined scenario profiles."""

from __future__ import annotations

from machine_world.types import Scenario, ScenarioEvent


def nominal(hours: float = 2.0) -> Scenario:
    """Steady nominal operation — Case A reference."""
    return Scenario(
        name="nominal",
        duration_s=hours * 3600,
        loop_demand_fn=lambda _t: 0.72,
        skip_startup=True,
        initial_state_overrides={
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
        },
    )


def case_b_fouling(hours: float = 504.0) -> Scenario:
    """Three-week fouling drift — Case B (accelerated fouling start)."""
    return Scenario(
        name="case_b_fouling",
        duration_s=hours * 3600,
        loop_demand_fn=lambda _t: 0.72,
        skip_startup=True,
        initial_state_overrides={
            "operating_mode": "Nominal",
            "shaft_speed_rpm": 11400,
            "igv_actual_pct": 56,
            "igv_cmd_pct": 56,
            "discharge_pressure_kpa": 620,
            "discharge_thermal_mass": 118,
            "discharge_temperature_c": 118,
            "oil_temperature_c": 51,
            "bearing_temp_de_c": 84,
            "bearing_temp_nde_c": 82,
            "lube_pressure_bar": 2.4,
            "fouling_uniform": 0.05,
        },
    )


def case_d_turndown(hours: float = 4.0) -> Scenario:
    """Low demand turndown with recycle — Case D."""
    def demand(t: float) -> float:
        if t < 1800:
            return 0.72
        return 0.35

    return Scenario(
        name="case_d_turndown",
        duration_s=hours * 3600,
        loop_demand_fn=demand,
        skip_startup=True,
        initial_state_overrides={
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
        },
    )


def seal_cascade(hours: float = 168.0) -> Scenario:
    """Seal weakening cascade — Case H pattern."""
    return Scenario(
        name="seal_cascade",
        duration_s=hours * 3600,
        loop_demand_fn=lambda _t: 0.72,
        skip_startup=True,
        events=[
            ScenarioEvent(time_s=3600, event_type="seal_leak", params={"differential_kpa": 20}),
        ],
        initial_state_overrides={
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
            "seal_differential_kpa": 34,
        },
    )


def random(hours: float = 24.0) -> Scenario:
    """Placeholder — use build_random_scenario(seed=...) for full stochastic config."""
    from machine_world.scenarios.random_scenario import build_random_scenario

    return build_random_scenario(hours=hours, seed=42)


SCENARIOS = {
    "nominal": nominal,
    "case_b_fouling": case_b_fouling,
    "case_d_turndown": case_d_turndown,
    "seal_cascade": seal_cascade,
    "random": random,
}
