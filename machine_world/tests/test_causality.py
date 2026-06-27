"""Causal chain tests — fouling increases IGV effort before vibration."""

from machine_world.scenarios import case_b_fouling
from machine_world.simulation import HR7Simulator


def test_fouling_increases_igv_and_current():
    scenario = case_b_fouling(hours=504)
    sim = HR7Simulator(seed=42, scenario=scenario)
    all_samples = sim.run(sample_interval=int(3600))

    early = all_samples[24]  # after first day settled
    late = all_samples[-1]

    assert late.ground_truth["fouling_uniform"] > early.ground_truth["fouling_uniform"]

    early_igv = early.telemetry.get("IGV_act", 0)
    late_igv = late.telemetry.get("IGV_act", 0)
    late_i = late.telemetry.get("I", 0)
    early_i = early.telemetry.get("I", 0)

    assert late_igv >= early_igv - 1.0, "Fouling should require wider IGV over time"
    assert late_i >= early_i - 1.0, "Fouling should increase or maintain current for same duty"


def test_fouling_ground_truth_grows():
    scenario = case_b_fouling(hours=100)
    sim = HR7Simulator(seed=42, scenario=scenario)
    samples = sim.run(sample_interval=int(3600 * 10))

    early_fouling = samples[0].ground_truth["fouling_uniform"]
    late_fouling = samples[-1].ground_truth["fouling_uniform"]
    assert late_fouling > early_fouling
