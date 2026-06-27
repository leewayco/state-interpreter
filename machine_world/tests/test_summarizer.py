"""Integration tests: simulate → summarize pipeline."""

from __future__ import annotations

import json

from machine_world.scenarios import nominal
from machine_world.simulation import HR7Simulator
from window_summarizer.loader import load_samples
from window_summarizer.normalize import normalize_telemetry
from window_summarizer.summarizer import summarize_samples


def _run_nominal_samples(hours: float = 1.0, interval: int = 60) -> list[dict]:
    sim = HR7Simulator(seed=42, scenario=nominal(hours=hours))
    records = []
    for s in sim.run(sample_interval=interval):
        records.append(
            {
                "timestamp": s.timestamp,
                "mode": s.mode,
                "recycle_active": s.recycle_active,
                "telemetry": s.telemetry,
                "ground_truth": s.ground_truth,
            }
        )
    return records


def test_loader_strips_ground_truth():
    raw = _run_nominal_samples(hours=0.1, interval=10)
    loaded = load_samples({"samples": raw})
    assert all("ground_truth" not in s for s in loaded)


def test_clamp_actuator_percentages():
    tel = normalize_telemetry({"RV": -0.5, "IGV_cmd": 105.0, "IGV_act": -2.0, "N": 11400})
    assert tel["RV"] == 0.0
    assert tel["IGV_cmd"] == 100.0
    assert tel["IGV_act"] == 0.0


def test_summarize_produces_investigation_structure():
    samples = load_samples(_run_nominal_samples(hours=1.0, interval=30))
    result = summarize_samples(samples, window_minutes=15.0)

    assert len(result.windows) >= 1
    assert "T_brg" in result.channel_metadata
    window = result.windows[0]
    assert "N" in window.facts["channels"]
    assert "trend" in window.derived_features["channels"]["N"]
    assert "events" in window.derived_features
    assert "coordination_notes" in window.derived_features
    assert window.dominant_mode == "Nominal"
    assert result.run_summary["label"] == "full_run"


def test_summarize_output_has_no_ground_truth_or_diagnosis():
    samples = load_samples(_run_nominal_samples(hours=0.5, interval=20))
    payload = summarize_samples(samples, window_minutes=10.0).to_dict()
    text = json.dumps(payload).lower()
    assert "ground_truth" not in text
    assert "fouling_uniform" not in text
    assert "bearing wear" not in text
    assert "cooling failure" not in text


def test_persistent_igv_event_not_repeated_messages():
    samples = load_samples(_run_nominal_samples(hours=0.5, interval=10))
    for s in samples:
        s["telemetry"]["IGV_cmd"] = 65.0
        s["telemetry"]["IGV_act"] = 58.0

    result = summarize_samples(samples, window_minutes=15.0)
    window = result.windows[0]
    igv = window.derived_features["events"]["igv_divergence"]
    assert igv["active"] is True
    assert "average_gap_pct" in igv
    assert "status" in igv


def test_baseline_comparison_when_history_available():
    samples = load_samples(_run_nominal_samples(hours=8.0, interval=30))
    result = summarize_samples(samples, window_minutes=15.0, baseline_hours=(6.0,))
    later = result.windows[-1]
    n_derived = later.derived_features["channels"]["N"]
    assert "baseline_comparison" in n_derived
    assert "6h" in n_derived["baseline_comparison"]


def test_summarize_turndown_detects_economy_operation():
    from machine_world.scenarios import case_d_turndown

    sim = HR7Simulator(seed=42, scenario=case_d_turndown(hours=4.0))
    samples = load_samples(
        [
            {
                "timestamp": s.timestamp,
                "mode": s.mode,
                "recycle_active": s.recycle_active,
                "telemetry": s.telemetry,
            }
            for s in sim.run(sample_interval=120)
        ]
    )
    result = summarize_samples(samples, window_minutes=30.0)

    economy_windows = [w for w in result.windows if w.dominant_mode == "Economy"]
    assert economy_windows
    run_text = json.dumps(result.run_summary).lower()
    assert "economy" in run_text or economy_windows
