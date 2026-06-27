#!/usr/bin/env python3
"""CLI entry point: simulate --seed 42 --scenario nominal --hours 24"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from machine_world.scenarios import SCENARIOS
from machine_world.scenarios.random_scenario import build_random_scenario
from machine_world.simulation import HR7Simulator


def _build_scenario(args: argparse.Namespace):
    if args.scenario == "random":
        hours = args.hours if args.hours is not None else 24.0
        return build_random_scenario(
            hours=hours,
            seed=args.seed,
            fault_rate=args.fault_rate,
            demand_volatility=args.demand_volatility,
            random_initial_state=not args.no_random_initial,
            sensor_fault_rate=args.sensor_fault_rate,
            maintenance_rate=args.maintenance_rate,
        )

    scenario_fn = SCENARIOS[args.scenario]
    return scenario_fn(args.hours) if args.hours else scenario_fn()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="KORVEX HR-7 Machine World simulator")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducibility")
    parser.add_argument(
        "--scenario",
        choices=list(SCENARIOS.keys()),
        default="nominal",
        help="Scenario profile",
    )
    parser.add_argument("--hours", type=float, default=None, help="Override scenario duration (hours)")
    parser.add_argument(
        "--interval",
        type=int,
        default=60,
        help="Sample every N ticks (default: 60 = 1 sample/minute at 1s ticks)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output JSON file (default: stdout)",
    )
    parser.add_argument(
        "--include-ground-truth",
        action="store_true",
        help="Include ground_truth in output (for evaluation only)",
    )
    parser.add_argument(
        "--fault-rate",
        type=float,
        default=0.12,
        help="(random) Probability per simulated hour of a fault event (0–1)",
    )
    parser.add_argument(
        "--demand-volatility",
        type=float,
        default=0.10,
        help="(random) Loop demand random-walk step size (std dev)",
    )
    parser.add_argument(
        "--sensor-fault-rate",
        type=float,
        default=0.08,
        help="(random) Probability per channel of an independent sensor fault (0–1)",
    )
    parser.add_argument(
        "--maintenance-rate",
        type=float,
        default=0.02,
        help="(random) Probability per simulated hour of a maintenance event (0–1)",
    )
    parser.add_argument(
        "--no-random-initial",
        action="store_true",
        help="(random) Start from healthy Case A-like state instead of random wear",
    )

    args = parser.parse_args(argv)
    scenario = _build_scenario(args)

    sim = HR7Simulator(seed=args.seed, scenario=scenario)
    samples = sim.run(sample_interval=args.interval)

    output_records = []
    for s in samples:
        record = {
            "timestamp": s.timestamp,
            "mode": s.mode,
            "recycle_active": s.recycle_active,
            "telemetry": s.telemetry,
        }
        if args.include_ground_truth:
            record["ground_truth"] = s.ground_truth
        output_records.append(record)

    payload: dict = {"samples": output_records}
    if scenario.metadata:
        payload["scenario_metadata"] = scenario.metadata

    text = json.dumps(payload if scenario.metadata else output_records, indent=2)

    if args.output:
        args.output.write_text(text, encoding="utf-8")
        print(f"Wrote {len(output_records)} samples to {args.output}", file=sys.stderr)
        if scenario.metadata:
            print(f"Scenario metadata: {scenario.metadata}", file=sys.stderr)
    else:
        print(text)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
