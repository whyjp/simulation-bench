"""Submission entry point.

Runs all six required scenarios on the synthetic-mine benchmark and writes
outputs to ``outputs/`` next to this file.

Usage:
    python run_experiment.py
    python run_experiment.py --benchmark-dir <path> --output-dir <path>
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path


def _default_repo_root(here: Path) -> Path:
    """Walk up to find the repo root (contains a ``benchmarks/`` directory)."""
    p = here.resolve()
    for ancestor in [p, *p.parents]:
        if (ancestor / "benchmarks" / "001_synthetic_mine_throughput").is_dir():
            return ancestor
    return here.resolve().parents[2]


def main() -> int:
    here = Path(__file__).parent
    repo_root = _default_repo_root(here)

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--benchmark-dir",
        type=Path,
        default=repo_root / "benchmarks" / "001_synthetic_mine_throughput",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=here / "outputs",
    )
    parser.add_argument("--replications", type=int, default=None, help="Override replications per scenario (default: per-scenario YAML, normally 30)")
    parser.add_argument("--scenarios", type=str, default=None, help="Comma-separated scenario filter (default: all 6 required)")
    args = parser.parse_args()

    code_dir = here / "code"
    if str(code_dir) not in sys.path:
        sys.path.insert(0, str(code_dir))

    from mine.experiment import run_all  # noqa: E402

    scenarios = None
    if args.scenarios:
        scenarios = [s.strip() for s in args.scenarios.split(",") if s.strip()]

    print(f"[run_experiment] benchmark_dir={args.benchmark_dir}")
    print(f"[run_experiment] output_dir   ={args.output_dir}")
    print(f"[run_experiment] replications ={args.replications or 'per-scenario YAML'}")
    print(f"[run_experiment] scenarios    ={scenarios or 'all 6 required'}")

    summary = run_all(
        args.benchmark_dir,
        args.output_dir,
        replications_override=args.replications,
        scenarios_filter=scenarios,
    )

    print("[run_experiment] done. Scenarios written:", list(summary["scenarios"].keys()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
