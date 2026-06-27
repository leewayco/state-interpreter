"""Reproducibility — identical seeds produce identical simulations."""

from machine_world.scenarios import nominal
from machine_world.simulation import HR7Simulator


def test_identical_seed_identical_output():
    scenario = nominal(hours=0.05)
    sim_a = HR7Simulator(seed=42, scenario=scenario)
    sim_b = HR7Simulator(seed=42, scenario=scenario)

    samples_a = sim_a.run(sample_interval=10)
    samples_b = sim_b.run(sample_interval=10)

    assert len(samples_a) == len(samples_b)
    for a, b in zip(samples_a, samples_b):
        assert a.telemetry == b.telemetry
        assert a.mode == b.mode


def test_different_seed_different_output():
    scenario = nominal(hours=0.05)
    sim_a = HR7Simulator(seed=42, scenario=scenario)
    sim_b = HR7Simulator(seed=99, scenario=scenario)

    samples_a = sim_a.run(sample_interval=10)
    samples_b = sim_b.run(sample_interval=10)

    assert samples_a[-1].telemetry != samples_b[-1].telemetry
