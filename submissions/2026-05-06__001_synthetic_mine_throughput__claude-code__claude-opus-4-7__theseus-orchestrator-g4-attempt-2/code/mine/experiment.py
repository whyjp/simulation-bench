"""Replication driver + summary aggregation + output writers."""
from __future__ import annotations

import csv
import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from statistics import mean, pstdev
from typing import Any, Sequence

from mine.scenarios import ScenarioConfig, apply_overrides, load_all_scenarios
from mine.sim import SimResult, simulate
from mine.topology import Topology, load_topology


REQUIRED_SCENARIOS = [
    "baseline",
    "trucks_4",
    "trucks_12",
    "ramp_upgrade",
    "crusher_slowdown",
    "ramp_closed",
]


def _safe_float(x: float | None) -> float | None:
    if x is None:
        return None
    if not math.isfinite(x):
        return None
    return float(x)


def _t_critical_95(df: int) -> float:
    """Two-sided t critical at 95% CI for given df. Hard-coded values for n=30 (df=29) ≈ 2.045."""
    table = {
        1: 12.706, 5: 2.571, 10: 2.228, 15: 2.131, 20: 2.086, 24: 2.064,
        29: 2.045, 30: 2.042, 40: 2.021, 60: 2.000, 120: 1.980, 999: 1.960,
    }
    if df <= 0:
        return 0.0
    keys = sorted(table.keys())
    chosen = keys[-1]
    for k in keys:
        if df <= k:
            chosen = k
            break
    return table[chosen]


def ci95(values: Sequence[float]) -> tuple[float, float, float]:
    """Return (mean, lo, hi) two-sided t-CI95."""
    if not values:
        return 0.0, 0.0, 0.0
    n = len(values)
    m = sum(values) / n
    if n == 1:
        return m, m, m
    var = sum((v - m) ** 2 for v in values) / (n - 1)
    sd = math.sqrt(var)
    se = sd / math.sqrt(n)
    t = _t_critical_95(n - 1)
    return float(m), float(m - t * se), float(m + t * se)


def _avg(xs: Sequence[float]) -> float:
    if not xs:
        return 0.0
    return float(sum(xs) / len(xs))


def aggregate(results: list[SimResult], scenario: ScenarioConfig, topology: Topology) -> dict[str, Any]:
    horizon = scenario.shift_length_hours * 60.0
    tonnes = [r.total_tonnes_delivered for r in results]
    tph = [r.total_tonnes_delivered / scenario.shift_length_hours for r in results]
    cycle_times: list[float] = []
    for r in results:
        cycle_times.extend(r.cycle_times_min)

    truck_utils: list[float] = []
    for r in results:
        if r.truck_count == 0:
            continue
        per_truck_util = [b / horizon for b in r.truck_busy_time.values()]
        if per_truck_util:
            truck_utils.append(_avg(per_truck_util))

    crusher_utils = [r.crusher_busy_time / horizon for r in results]

    loader_ids = sorted({lid for r in results for lid in r.loader_busy_time})
    loader_util_per: dict[str, list[float]] = {lid: [] for lid in loader_ids}
    for r in results:
        for lid in loader_ids:
            loader_util_per[lid].append(r.loader_busy_time.get(lid, 0.0) / horizon)
    loader_util_mean = {lid: _avg(v) for lid, v in loader_util_per.items()}

    loader_queue_means: dict[str, list[float]] = {lid: [] for lid in loader_ids}
    for r in results:
        for lid in loader_ids:
            waits = r.loader_queue_waits.get(lid, [])
            if waits:
                loader_queue_means[lid].append(_avg(waits))
    loader_queue_mean_overall = _avg([_avg(v) for v in loader_queue_means.values() if v])

    crusher_queue_means = [_avg(r.crusher_queue_waits) for r in results if r.crusher_queue_waits]

    edge_ids = sorted({eid for r in results for eid in r.edge_busy_time})
    edge_util_mean = {eid: _avg([r.edge_busy_time.get(eid, 0.0) / horizon for r in results]) for eid in edge_ids}

    bottlenecks: list[dict[str, Any]] = []
    for lid, u in loader_util_mean.items():
        bottlenecks.append({
            "resource_id": lid,
            "kind": "loader",
            "utilisation": float(u),
            "average_queue_min": float(_avg(loader_queue_means[lid])),
        })
    bottlenecks.append({
        "resource_id": "CRUSH",
        "kind": "crusher",
        "utilisation": float(_avg(crusher_utils)),
        "average_queue_min": float(_avg(crusher_queue_means)),
    })
    for eid, u in edge_util_mean.items():
        bottlenecks.append({
            "resource_id": eid,
            "kind": "edge",
            "utilisation": float(u),
            "average_queue_min": 0.0,
        })
    bottlenecks.sort(key=lambda b: b["utilisation"], reverse=True)
    top_bottlenecks = bottlenecks[:3]

    m_t, lo_t, hi_t = ci95(tonnes)
    m_h, lo_h, hi_h = ci95(tph)

    return {
        "replications": len(results),
        "shift_length_hours": float(scenario.shift_length_hours),
        "total_tonnes_mean": _safe_float(m_t) or 0.0,
        "total_tonnes_ci95_low": _safe_float(lo_t) or 0.0,
        "total_tonnes_ci95_high": _safe_float(hi_t) or 0.0,
        "tonnes_per_hour_mean": _safe_float(m_h) or 0.0,
        "tonnes_per_hour_ci95_low": _safe_float(lo_h) or 0.0,
        "tonnes_per_hour_ci95_high": _safe_float(hi_h) or 0.0,
        "average_cycle_time_min": float(_avg(cycle_times)),
        "truck_utilisation_mean": float(_avg(truck_utils)),
        "loader_utilisation": {lid: float(v) for lid, v in loader_util_mean.items()},
        "crusher_utilisation": float(_avg(crusher_utils)),
        "average_loader_queue_time_min": float(loader_queue_mean_overall),
        "average_crusher_queue_time_min": float(_avg(crusher_queue_means)),
        "top_bottlenecks": top_bottlenecks,
    }


_RESULTS_FIELDS = [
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
]

_EVENT_FIELDS = [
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


def _result_row(r: SimResult, scenario: ScenarioConfig) -> dict[str, Any]:
    horizon = scenario.shift_length_hours * 60.0
    truck_util = _avg([b / horizon for b in r.truck_busy_time.values()]) if r.truck_busy_time else 0.0
    crusher_util = r.crusher_busy_time / horizon if horizon > 0 else 0.0
    loader_q = _avg([w for waits in r.loader_queue_waits.values() for w in waits])
    crusher_q = _avg(r.crusher_queue_waits)
    return {
        "scenario_id": r.scenario_id,
        "replication": r.replication,
        "random_seed": r.seed,
        "total_tonnes_delivered": r.total_tonnes_delivered,
        "tonnes_per_hour": r.total_tonnes_delivered / scenario.shift_length_hours,
        "average_truck_cycle_time_min": _avg(r.cycle_times_min),
        "average_truck_utilisation": truck_util,
        "crusher_utilisation": crusher_util,
        "average_loader_queue_time_min": loader_q,
        "average_crusher_queue_time_min": crusher_q,
    }


def run_all(benchmark_dir: Path, output_dir: Path, *, replications_override: int | None = None, scenarios_filter: list[str] | None = None) -> dict[str, Any]:
    benchmark_dir = Path(benchmark_dir)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    data_dir = benchmark_dir / "data"
    scenarios_dir = data_dir / "scenarios"

    base_topology = load_topology(data_dir)
    scenarios_all = load_all_scenarios(scenarios_dir)

    requested = scenarios_filter or REQUIRED_SCENARIOS
    requested_set = set(requested)
    sorted_scenario_ids = [sid for sid in REQUIRED_SCENARIOS if sid in requested_set]
    for sid in sorted(scenarios_all):
        if sid not in requested_set:
            continue
        if sid not in sorted_scenario_ids:
            sorted_scenario_ids.append(sid)

    summary_scenarios: dict[str, dict[str, Any]] = {}
    all_result_rows: list[dict[str, Any]] = []
    all_events: list[dict[str, Any]] = []

    for s_idx, sid in enumerate(sorted_scenario_ids):
        if sid not in scenarios_all:
            print(f"[warn] scenario {sid} not found, skipping")
            continue
        scenario = scenarios_all[sid]
        n_reps = replications_override if replications_override is not None else scenario.replications
        topology_s = apply_overrides(base_topology, scenario)
        sim_results: list[SimResult] = []
        for rep in range(n_reps):
            seed = scenario.base_random_seed + 10000 * s_idx + rep
            res = simulate(topology_s, scenario, seed=seed, replication=rep)
            sim_results.append(res)
            all_result_rows.append(_result_row(res, scenario))
            for ev in res.events:
                all_events.append({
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
        summary_scenarios[sid] = aggregate(sim_results, scenario, topology_s)

    results_csv = output_dir / "results.csv"
    with results_csv.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=_RESULTS_FIELDS)
        writer.writeheader()
        for row in all_result_rows:
            writer.writerow(row)

    event_csv = output_dir / "event_log.csv"
    with event_csv.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=_EVENT_FIELDS)
        writer.writeheader()
        for row in all_events:
            writer.writerow(row)

    summary = {
        "benchmark_id": "001_synthetic_mine_throughput",
        "scenarios": summary_scenarios,
        "key_assumptions": [
            "Loading and dumping times are sampled from truncated normal distributions parameterised by the per-loader / per-dump CSV mean and SD; samples below 0.1 min are clamped to 0.1 min.",
            "Travel time per edge equals (distance_m / max_speed_kph) converted to minutes, divided by the truck loaded/empty speed factor, multiplied by 1 + N(0, cv=0.10).",
            "Capacity-1 road segments (the narrow ramp E03_UP/E03_DOWN, pit access roads, and the crusher approach) are modelled as per-direction SimPy Resources held for the entire traversal time.",
            "Trucks are dispatched using nearest_available_loader with shortest_expected_cycle_time tie-break (per baseline scenario YAML).",
            "Throughput is counted only on dump_end events whose simulation time is within the 8-hour shift; partial last cycles are excluded.",
            "Each replication uses a deterministic seed = base + 10000 * scenario_index + replication_index.",
        ],
        "model_limitations": [
            "Routing is shortest-time on the static active subgraph; no online queue-aware re-routing.",
            "No collision/overtaking modelling — capacity-1 lanes use mutual-exclusion semantics only.",
            "MAINT (maintenance) and WASTE nodes are present in the topology but excluded from the simulated truck cycle since the prompt focuses on ore-to-crusher haulage.",
            "Trucks do not return to PARK at the end of the shift; the in-flight last cycle is truncated at simulation horizon.",
            "Confidence intervals assume approximate normality of replication-level outputs (n=30, t-distribution).",
        ],
        "additional_scenarios_proposed": [],
    }

    with (output_dir / "summary.json").open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    return summary
