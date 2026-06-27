"""Tests for stochastic random scenario."""

from machine_world.scenarios.random_scenario import build_random_scenario
from machine_world.simulation import HR7Simulator


def test_random_scenario_reproducible():
    s1 = build_random_scenario(hours=24.0, seed=99, fault_rate=0.5)
    s2 = build_random_scenario(hours=24.0, seed=99, fault_rate=0.5)

    assert s1.metadata == s2.metadata
    assert len(s1.events) == len(s2.events)
    assert s1.sensor_faults == s2.sensor_faults
    if s1.events:
        assert s1.events[0].event_type == s2.events[0].event_type
        assert s1.events[0].time_s == s2.events[0].time_s


def test_random_scenario_generates_faults_and_events():
    scenario = build_random_scenario(hours=48.0, seed=7, fault_rate=0.4)
    assert scenario.name == "random"
    assert len(scenario.events) > 0
    assert scenario.metadata["event_count"] == len(scenario.events)


def test_random_demand_varies_operating_mode():
    scenario = build_random_scenario(
        hours=6.0,
        seed=123,
        fault_rate=0.0,
        demand_volatility=0.25,
        sensor_fault_rate=0.0,
        random_initial_state=False,
    )
    sim = HR7Simulator(seed=123, scenario=scenario)
    samples = sim.run(sample_interval=600)

    modes = {s.mode for s in samples}
    demands = {round(s.ground_truth["loop_demand"], 2) for s in samples}

    assert len(demands) > 1, "Volatile demand should produce multiple demand levels"
    assert modes.intersection({"Economy", "HighLoad", "Nominal"})


def test_random_simulation_runs():
    scenario = build_random_scenario(hours=0.5, seed=42, fault_rate=0.3)
    sim = HR7Simulator(seed=42, scenario=scenario)
    samples = sim.run(sample_interval=30)
    assert len(samples) > 0
    assert "I" in samples[-1].telemetry
