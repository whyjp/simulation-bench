"""Write results.csv, summary.json, event_log.csv from a list of ReplicationResult."""

from __future__ import annotations

import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean

import numpy as np
from scipy import stats

from .data_io import Scenario


RESULTS_FIELDS = [
    "scenario_id",
    "replication",
    "random_seed",
    "total_tonnes_delivered",
    "tonnes_per_hour",
    "average_truck_cycle_time_min",
    "average_truck_utilisation",
    "crusher_utilisation",
    "average_loader_queue_time_min",
    "average_crusher_queue_time_min",
    "loader_utilisation_L_N",
    "loader_utilisation_L_S",
    "edge_utilisation_E03_UP",
    "edge_utilisation_E03_DOWN",
    "edge_utilisation_E05_TO_CRUSH",
    "edge_utilisation_E05_FROM_CRUSH",
]


EVENT_LOG_FIELDS = [
    "time_min",
    "replication",
    "scenario_id",
    "truck_id",
    "event_type",
    "from_node",
    "to_node",
    "location",
    "loaded",
    "payload_tonnes",
    "resource_id",
    "queue_length",
]


def _ci95(values: list[float]) -> tuple[float, float, float]:
    arr = np.array(values, dtype=float)
    if len(arr) <= 1:
        m = float(arr.mean()) if len(arr) else 0.0
        return (m, m, m)
    m = float(arr.mean())
    sem = float(stats.sem(arr))
    if sem == 0 or not math.isfinite(sem):
        return (m, m, m)
    lo, hi = stats.t.interval(0.95, len(arr) - 1, loc=m, scale=sem)
    return (m, float(lo), float(hi))


def write_outputs(reps: list, scenarios: dict[str, Scenario], outdir: Path) -> None:
    outdir.mkdir(parents=True, exist_ok=True)

    # ---- results.csv ----
    with (outdir / "results.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=RESULTS_FIELDS)
        w.writeheader()
        for r in reps:
            w.writerow({
                "scenario_id": r.scenario_id,
                "replication": r.rep_idx,
                "random_seed": r.random_seed,
                "total_tonnes_delivered": round(r.total_tonnes_delivered, 3),
                "tonnes_per_hour": round(r.tonnes_per_hour, 3),
                "average_truck_cycle_time_min": round(r.average_cycle_time_min, 3),
                "average_truck_utilisation": round(r.average_truck_utilisation, 4),
                "crusher_utilisation": round(r.crusher_utilisation, 4),
                "average_loader_queue_time_min": round(
                    mean(r.loader_queue_waits_min) if r.loader_queue_waits_min else 0.0, 4),
                "average_crusher_queue_time_min": round(
                    mean(r.crusher_queue_waits_min) if r.crusher_queue_waits_min else 0.0, 4),
                "loader_utilisation_L_N": round(r.loader_utilisation.get("L_N", 0.0), 4),
                "loader_utilisation_L_S": round(r.loader_utilisation.get("L_S", 0.0), 4),
                "edge_utilisation_E03_UP": round(r.edge_utilisation.get("E03_UP", 0.0), 4),
                "edge_utilisation_E03_DOWN": round(r.edge_utilisation.get("E03_DOWN", 0.0), 4),
                "edge_utilisation_E05_TO_CRUSH": round(r.edge_utilisation.get("E05_TO_CRUSH", 0.0), 4),
                "edge_utilisation_E05_FROM_CRUSH": round(r.edge_utilisation.get("E05_FROM_CRUSH", 0.0), 4),
            })

    # ---- event_log.csv ----
    with (outdir / "event_log.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=EVENT_LOG_FIELDS)
        w.writeheader()
        for r in reps:
            for ev in r.events:
                w.writerow({
                    "time_min": ev.time_min,
                    "replication": ev.replication,
                    "scenario_id": ev.scenario_id,
                    "truck_id": ev.truck_id,
                    "event_type": ev.event_type,
                    "from_node": ev.from_node,
                    "to_node": ev.to_node,
                    "location": ev.location,
                    "loaded": ev.loaded,
                    "payload_tonnes": ev.payload_tonnes,
                    "resource_id": ev.resource_id,
                    "queue_length": ev.queue_length,
                })

    # ---- summary.json ----
    by_scenario = defaultdict(list)
    for r in reps:
        by_scenario[r.scenario_id].append(r)

    summary: dict = {
        "benchmark_id": "001_synthetic_mine_throughput",
        "scenarios": {},
        "key_assumptions": [
            "ASSUMPTION-A1: tonnes counted only for dump events that complete within the shift window; in-progress dumps at shift end are not counted.",
            "ASSUMPTION-A2: routing is static shortest-time per scenario (no queue-aware re-routing). Dispatcher (loader pick) IS queue-aware.",
            "ASSUMPTION-A3: travel-time noise is a multiplicative lognormal factor with cv=0.10 (from baseline.yaml).",
            "ASSUMPTION-A4: crusher_slowdown honours dump_point_overrides.D_CRUSH for the dump-time distribution.",
            "ASSUMPTION-A5: top_bottlenecks = resources with utilisation >= 0.85, ordered most-bound first.",
            "Trucks 100% available; no breakdowns or fuelling stops; uniform 100t payload; loader chosen by nearest_available + shortest expected cycle.",
            "E03_UP and E03_DOWN treated as two independent capacity-1 SimPy resources (data already simplified the physical lane this way).",
            "First N trucks (N=truck_count) are used; the trucks.csv contains 12 records.",
        ],
        "model_limitations": [
            "No truck breakdowns, fuelling stops, or shift changes.",
            "Single ore type / uniform 100t payload; no grade variability.",
            "Static shortest-time routing — does not re-route if a downstream queue grows.",
            "Travel-time noise applied multiplicatively as a single lognormal cv per scenario; per-edge or per-traversal heteroscedasticity is not modelled.",
            "Waste dump and maintenance node are declared but not exercised by any required scenario.",
        ],
        "additional_scenarios_proposed": [],
    }

    for sid, rs in by_scenario.items():
        tonnes = [r.total_tonnes_delivered for r in rs]
        tph = [r.tonnes_per_hour for r in rs]
        cyc = [r.average_cycle_time_min for r in rs if r.average_cycle_time_min > 0]
        truck_util = [r.average_truck_utilisation for r in rs]
        crusher_util = [r.crusher_utilisation for r in rs]
        loader_util_LN = [r.loader_utilisation.get("L_N", 0.0) for r in rs]
        loader_util_LS = [r.loader_utilisation.get("L_S", 0.0) for r in rs]
        loader_q = [mean(r.loader_queue_waits_min) if r.loader_queue_waits_min else 0.0 for r in rs]
        crusher_q = [mean(r.crusher_queue_waits_min) if r.crusher_queue_waits_min else 0.0 for r in rs]

        # Bottleneck ranking
        all_utils: dict[str, float] = {
            "crusher:D_CRUSH": float(np.mean(crusher_util)) if crusher_util else 0.0,
            "loader:L_N": float(np.mean(loader_util_LN)) if loader_util_LN else 0.0,
            "loader:L_S": float(np.mean(loader_util_LS)) if loader_util_LS else 0.0,
        }
        for eid in ("E03_UP", "E03_DOWN", "E05_TO_CRUSH", "E05_FROM_CRUSH",
                    "E07_TO_LOAD_N", "E07_FROM_LOAD_N",
                    "E09_TO_LOAD_S", "E09_FROM_LOAD_S"):
            vals = [r.edge_utilisation.get(eid, 0.0) for r in rs]
            if any(v > 0 for v in vals):
                all_utils[f"edge:{eid}"] = float(np.mean(vals))
        ranked = sorted(all_utils.items(), key=lambda kv: kv[1], reverse=True)
        bottlenecks = [{"resource": k, "utilisation": round(v, 4)}
                       for k, v in ranked if v >= 0.85]
        if not bottlenecks and ranked:
            bottlenecks = [{"resource": ranked[0][0],
                            "utilisation": round(ranked[0][1], 4),
                            "note": "highest-utilisation resource (below 0.85 threshold)"}]

        m_t, lo_t, hi_t = _ci95(tonnes)
        m_h, lo_h, hi_h = _ci95(tph)

        summary["scenarios"][sid] = {
            "replications": len(rs),
            "shift_length_hours": scenarios[sid].shift_length_hours,
            "truck_count": scenarios[sid].truck_count,
            "total_tonnes_mean": round(m_t, 3),
            "total_tonnes_ci95_low": round(lo_t, 3),
            "total_tonnes_ci95_high": round(hi_t, 3),
            "tonnes_per_hour_mean": round(m_h, 3),
            "tonnes_per_hour_ci95_low": round(lo_h, 3),
            "tonnes_per_hour_ci95_high": round(hi_h, 3),
            "average_cycle_time_min": round(float(np.mean(cyc)) if cyc else 0.0, 3),
            "truck_utilisation_mean": round(float(np.mean(truck_util)) if truck_util else 0.0, 4),
            "loader_utilisation": {
                "L_N": round(float(np.mean(loader_util_LN)) if loader_util_LN else 0.0, 4),
                "L_S": round(float(np.mean(loader_util_LS)) if loader_util_LS else 0.0, 4),
            },
            "crusher_utilisation": round(float(np.mean(crusher_util)) if crusher_util else 0.0, 4),
            "average_loader_queue_time_min": round(float(np.mean(loader_q)) if loader_q else 0.0, 4),
            "average_crusher_queue_time_min": round(float(np.mean(crusher_q)) if crusher_q else 0.0, 4),
            "top_bottlenecks": bottlenecks,
        }

    with (outdir / "summary.json").open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
