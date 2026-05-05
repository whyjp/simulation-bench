"""End-to-end runner: load data, run all 6 scenarios × N replications, write outputs.

Usage:
    python run_experiment.py
    python run_experiment.py --quick           # 3 reps for fast smoke
    python run_experiment.py --scenario baseline
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent

# Allow running from inside the submission folder; resolve repo data dir.
DATA_DIR = REPO_ROOT / "benchmarks" / "001_synthetic_mine_throughput" / "data"
OUTPUT_DIR = ROOT / "outputs"

# Make `mine_sim` importable when run from anywhere.
sys.path.insert(0, str(ROOT))

from mine_sim.data_io import load_inputs, load_scenarios
from mine_sim.simulation import run_replication
from mine_sim.invariants import check_all
from mine_sim.outputs import write_outputs


REQUIRED_SCENARIOS = [
    "baseline",
    "trucks_4",
    "trucks_12",
    "ramp_upgrade",
    "crusher_slowdown",
    "ramp_closed",
]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenario", default=None,
                        help="Run only this scenario id (default: all 6 required)")
    parser.add_argument("--quick", action="store_true",
                        help="Use 3 replications for fast smoke")
    parser.add_argument("--data-dir", default=str(DATA_DIR))
    parser.add_argument("--output-dir", default=str(OUTPUT_DIR))
    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    output_dir = Path(args.output_dir)

    inputs = load_inputs(data_dir)
    scenarios = load_scenarios(data_dir)

    targets = [args.scenario] if args.scenario else REQUIRED_SCENARIOS
    missing = [s for s in targets if s not in scenarios]
    if missing:
        print(f"Unknown scenarios: {missing}", file=sys.stderr)
        return 2

    all_reps = []
    t0 = time.perf_counter()
    for sid in targets:
        scen = scenarios[sid]
        n_reps = 3 if args.quick else scen.replications
        print(f"[{sid}] running {n_reps} reps × {scen.truck_count} trucks × "
              f"{scen.shift_length_hours}h shift ...", flush=True)
        for rep in range(n_reps):
            r = run_replication(inputs, scen, rep_idx=rep)
            check_all(r, scen)
            all_reps.append(r)
        sub = [r for r in all_reps if r.scenario_id == sid]
        mean_tph = sum(x.tonnes_per_hour for x in sub) / len(sub)
        print(f"[{sid}] done. mean tonnes/h = {mean_tph:.1f}", flush=True)

    write_outputs(all_reps, scenarios, output_dir)
    elapsed = time.perf_counter() - t0
    print(f"Total wall: {elapsed:.1f}s; reps written: {len(all_reps)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
