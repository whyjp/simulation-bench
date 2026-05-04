"""Entry point — runs all required scenarios and writes outputs/."""
from __future__ import annotations

import argparse
import os
import shutil
import sys
import time
from pathlib import Path

# Allow running as `python run_experiment.py` from the submission dir.
_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

from mine_sim.experiment import run_scenario
from mine_sim.io_outputs import (write_event_log_csv, write_results_csv,
                                  write_summary_json)
from mine_sim.metrics import aggregate
from mine_sim.scenario import load_all_scenarios
from mine_sim.topology import Topology


REQUIRED_SCENARIOS = [
    "baseline",
    "trucks_4",
    "trucks_12",
    "ramp_upgrade",
    "crusher_slowdown",
    "ramp_closed",
]


KEY_ASSUMPTIONS = [
    "Truck payload is fixed at 100 t per cycle (from trucks.csv).",
    "Loading and dumping times follow truncated normals with mean/sd from CSV; floor at 10% of mean.",
    "Travel-time noise is multiplicative truncated normal with CV 0.10 (per scenario YAML), floor 10% of base.",
    "Loaded trucks travel at loaded_speed_factor × max_edge_speed; empty trucks at empty_speed_factor.",
    "Edges with capacity < 999 are modelled as SimPy Resource(capacity=int) shared across both directions only when explicitly the same edge_id; here the supplied edges already split UP/DOWN as separate ids.",
    "Routing uses time-weighted shortest path on the open subgraph, recomputed once per scenario at startup.",
    "Closed edges (`closed: true` after override) are removed from the routing graph.",
    "Tonnes are accounted only on dump_end events at the scenario.dump_destination (CRUSH); waste dumps are not modelled in the baseline routing.",
    "Random seeds are deterministic: base_seed + scenario_index*1_000_003 + replication_index.",
]


MODEL_LIMITATIONS = [
    "Truck breakdowns, fuelling, and operator shift changes are not modelled.",
    "Maintenance bay (MAINT node) and waste dump are present in the data but not used by the dispatch policy in these scenarios.",
    "Speed factors apply uniformly along an edge — no within-edge acceleration/deceleration model.",
    "Capacity-constrained edges block FIFO via SimPy Resource queues; in reality, passing bays could permit limited overtaking.",
    "Routing is recomputed once per scenario; trucks do not re-plan if a queue spike makes a different path preferable mid-shift.",
    "Truck utilisation uses a simple (shift - queue_wait) / shift definition that treats travel time as productive.",
]


ADDITIONAL_SCENARIOS_PROPOSED = [
    {
        "scenario_id": "double_crusher",
        "purpose": "Hypothetical second crusher to test whether the crusher itself or the ramp is the dominant bottleneck.",
        "rationale": "If throughput rises substantially with two crushers, the dump face is the constraint; if not, the ramp dominates."
    }
]


def _resolve_data_dir(cli_arg: str | None) -> Path:
    if cli_arg:
        return Path(cli_arg).resolve()
    if env := os.environ.get("MINE_DATA_DIR"):
        return Path(env).resolve()
    # Default: repo-relative path two levels up (submissions/<dir> → repo root)
    candidate = _HERE.parent.parent / "benchmarks" / "001_synthetic_mine_throughput" / "data"
    return candidate.resolve()


def _emit_root_readme_into_outputs(outputs_dir: Path) -> None:
    """Copy the submission root README (if present) into outputs/ so the
    evaluator's required-file check sees it inside outputs/."""
    src = _HERE / "README.md"
    dst = outputs_dir / "README.md"
    if src.exists() and src != dst:
        shutil.copyfile(src, dst)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run synthetic mine throughput simulation.")
    parser.add_argument("--data-dir", default=None,
                        help="Path to benchmark data dir (overrides env MINE_DATA_DIR).")
    parser.add_argument("--outputs-dir", default=str(_HERE / "outputs"),
                        help="Where to write results.csv, event_log.csv, summary.json, ...")
    parser.add_argument("--scenarios", nargs="*", default=None,
                        help="Subset of scenarios to run (default: all 6).")
    args = parser.parse_args()

    data_dir = _resolve_data_dir(args.data_dir)
    if not data_dir.exists():
        sys.stderr.write(f"data dir not found: {data_dir}\n")
        return 2

    outputs_dir = Path(args.outputs_dir).resolve()
    outputs_dir.mkdir(parents=True, exist_ok=True)

    scenarios_dir = data_dir / "scenarios"
    sids = args.scenarios if args.scenarios else REQUIRED_SCENARIOS
    print(f"Loading topology from {data_dir} ...")
    topology = Topology.from_data_dir(data_dir)
    print(f"  nodes: {len(topology.nodes)}  edges: {len(topology.edges)}  "
          f"trucks: {len(topology.trucks)}  loaders: {len(topology.loaders)}  "
          f"dump_points: {len(topology.dump_points)}")

    scenarios = load_all_scenarios(scenarios_dir, sids)

    all_results = []
    summaries = []
    event_log: list[dict] = []
    started = time.perf_counter()
    for idx, sc in enumerate(scenarios):
        t0 = time.perf_counter()
        print(f"[{idx+1}/{len(scenarios)}] {sc.scenario_id}: {sc.replications} reps × "
              f"{sc.shift_minutes:.0f} min, trucks={sc.truck_count}")
        results = run_scenario(topology, sc, idx, event_log)
        summaries.append(aggregate(sc.scenario_id, sc.shift_minutes, results))
        all_results.extend(results)
        print(f"  done in {time.perf_counter() - t0:.1f}s; "
              f"mean tonnes = {summaries[-1].total_tonnes_mean:.1f}")

    write_results_csv(outputs_dir / "results.csv", all_results)
    write_event_log_csv(outputs_dir / "event_log.csv", event_log)
    write_summary_json(outputs_dir / "summary.json",
                       summaries=summaries,
                       benchmark_id="001_synthetic_mine_throughput",
                       key_assumptions=KEY_ASSUMPTIONS,
                       model_limitations=MODEL_LIMITATIONS,
                       additional_scenarios_proposed=ADDITIONAL_SCENARIOS_PROPOSED)
    _emit_root_readme_into_outputs(outputs_dir)

    elapsed = time.perf_counter() - started
    print(f"All scenarios complete in {elapsed:.1f}s. Outputs in {outputs_dir}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
