#!/usr/bin/env python3
"""CLI: summarize telemetry JSON into operational window summaries."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from window_summarizer.loader import extract_source_metadata, load_samples
from window_summarizer.summarizer import summarize_samples


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Summarize HR-7 telemetry into investigation-oriented windows (RFC-002 Layer 6)"
    )
    parser.add_argument(
        "--input",
        "-i",
        type=Path,
        default=None,
        help="Telemetry JSON from simulate (default: stdin)",
    )
    parser.add_argument(
        "--output",
        "-o",
        type=Path,
        default=None,
        help="Output JSON file (default: stdout)",
    )
    parser.add_argument(
        "--window-minutes",
        type=float,
        default=15.0,
        help="Window size in simulated minutes (default: 15)",
    )
    parser.add_argument(
        "--baseline-hours",
        type=float,
        nargs="+",
        default=[6.0, 24.0],
        help="Baseline lookback horizons in simulated hours (default: 6 24)",
    )

    args = parser.parse_args(argv)

    if args.input:
        samples = load_samples(args.input)
    else:
        samples = load_samples(sys.stdin.read())

    source_metadata = extract_source_metadata(samples)
    result = summarize_samples(
        samples,
        window_minutes=args.window_minutes,
        baseline_hours=tuple(args.baseline_hours),
        source_metadata=source_metadata,
    )
    payload = json.dumps(result.to_dict(), indent=2)

    if args.output:
        args.output.write_text(payload, encoding="utf-8")
        print(
            f"Wrote {len(result.windows)} window summaries to {args.output}",
            file=sys.stderr,
        )
    else:
        print(payload)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
