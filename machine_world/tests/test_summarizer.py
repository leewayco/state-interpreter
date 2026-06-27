"""Integration tests: simulate → summarize pipeline."""

from __future__ import annotations

import json

from machine_world.scenarios import nominal
from machine_world.simulation import HR7Simulator
from window_summarizer.loader import load_samples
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
    wrapped = {"samples": raw}
    loaded = load_samples(wrapped)
    assert all("ground_truth" not in s for s in loaded)


def test_summarize_produces_windows():
    samples = load_samples(_run_nominal_samples(hours=1.0, interval=30))
    result = summarize_samples(samples, window_minutes=15.0)

    assert result.window_count >= 1
    window = result.windows[0]
    assert "N" in window.channels
    assert window.channels["N"].trend in ("rising", "falling", "stable", "oscillating")
    assert window.dominant_mode == "Nominal"


def test_summarize_output_has_no_ground_truth():
    samples = load_samples(_run_nominal_samples(hours=0.5, interval=20))
    payload = summarize_samples(samples, window_minutes=10.0).to_dict()
    text = json.dumps(payload)
    assert "ground_truth" not in text
    assert "fouling_uniform" not in text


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
    assert economy_windows, "Turndown scenario should produce Economy-mode windows"
    cross = " ".join(result.cross_window_notes).lower()
    assert "economy" in cross or any(w.mode_transitions for w in result.windows)
