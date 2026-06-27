"""Case A nominal bands — healthy machine at load."""

from machine_world.scenarios import nominal
from machine_world.simulation import HR7Simulator


def _near(value: float, target: float, tolerance: float) -> bool:
    return abs(value - target) <= tolerance


def test_case_a_nominal_bands():
    scenario = nominal(hours=1.0)
    sim = HR7Simulator(seed=42, scenario=scenario)

    # Let machine settle
    samples = sim.run(sample_interval=60)
    last = samples[-1].telemetry

    assert _near(last["N"], 11400, 300)
    assert _near(last["I"], 235, 40)
    assert _near(last["P_s"], 146, 5)
    assert _near(last["P_d"], 620, 25)
    assert _near(last["T_s"], 38, 5)
    assert 100 <= last["T_d"] <= 140
    assert 1.0 <= last["V_x"] <= 5.0
    assert abs(last["Z"]) <= 50
    assert _near(last["P_oil"], 2.4, 0.3)
    assert 45 <= last["T_oil"] <= 60
    assert 70 <= last["T_brg"] <= 100
    assert _near(last["Q_c"], 119, 10)
    assert 50 <= last["IGV_act"] <= 75
    assert last["RV"] < 10
    assert _near(last["P_seal"], 34, 10)

    gap = abs(last.get("IGV_cmd", 0) - last.get("IGV_act", 0))
    assert gap < 5, "IGV command and actual should agree in healthy nominal"
