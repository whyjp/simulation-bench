"""Single-replication runner.

Builds env, graph, registry, schedules `truck_count` truck processes,
runs until shift_min, then bundles results.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import networkx as nx
import simpy

from .data_io import Inputs, Scenario
from .graph import build_graph, precompute_paths
from .registry import build_registry, ResourceRegistry
from .truck import truck_proc, Recorder


@dataclass
class ReplicationResult:
    scenario_id: str
    rep_idx: int
    random_seed: int
    total_tonnes_delivered: float
    tonnes_per_hour: float
    truck_count: int
    cycles: list = field(default_factory=list)
    events: list = field(default_factory=list)
    loader_queue_waits_min: list = field(default_factory=list)
    crusher_queue_waits_min: list = field(default_factory=list)
    crusher_utilisation: float = 0.0
    loader_utilisation: dict = field(default_factory=dict)
    edge_utilisation: dict = field(default_factory=dict)
    average_cycle_time_min: float = 0.0
    average_truck_utilisation: float = 0.0


def _build_path_lengths(g: nx.DiGraph) -> dict[tuple[str, str], float]:
    """Mean-time travel estimate for dispatcher scoring (loaded=True)."""
    out: dict[tuple[str, str], float] = {}
    # Use loaded times so the dispatcher accounts for the heavier leg.
    for src in g.nodes:
        try:
            lengths = nx.single_source_dijkstra_path_length(
                g, src, weight=lambda u, v, d: None if d.get("closed") else d["time_loaded_min"]
            )
            for dst, val in lengths.items():
                out[(src, dst)] = val
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            continue
    return out


def run_replication(
    inputs: Inputs,
    scenario: Scenario,
    rep_idx: int,
) -> ReplicationResult:
    # Deterministic, process-stable scenario hash (Python's built-in hash() is
    # randomly salted per process, which would make seeds non-reproducible).
    sid_hash = int(hashlib.md5(scenario.scenario_id.encode("utf-8")).hexdigest()[:8], 16)
    seed = scenario.base_random_seed + 1000 * rep_idx + sid_hash % 1000
    seed &= 0x7FFFFFFF
    rng = np.random.default_rng(seed)

    env = simpy.Environment()
    g, edges = build_graph(inputs, scenario)
    reg = build_registry(env, inputs, scenario, edges)

    # Precompute the canonical paths used by every truck cycle.
    loader_node_ids = [ld.node_id for ld in inputs.loaders.values()]
    park_id = inputs.trucks[0].start_node  # all trucks start at PARK
    crusher_id = "CRUSH"
    path_cache: dict[tuple[str, str, bool], list[str]] = {}
    # PARK -> each loader (empty)
    for lid in loader_node_ids:
        path_cache[(park_id, lid, False)] = _safe_path(g, park_id, lid, False)
    # loader -> crusher (loaded), crusher -> loader (empty)
    for lid in loader_node_ids:
        path_cache[(lid, crusher_id, True)] = _safe_path(g, lid, crusher_id, True)
        path_cache[(crusher_id, lid, False)] = _safe_path(g, crusher_id, lid, False)

    edge_data_lookup = {d["edge_id"]: d for _, _, d in g.edges(data=True)}
    path_lengths = _build_path_lengths(g)

    rec = Recorder(scenario_id=scenario.scenario_id, rep_idx=rep_idx)

    truck_subset = inputs.trucks[: scenario.truck_count]
    for idx, truck in enumerate(truck_subset):
        env.process(truck_proc(
            env=env,
            truck_idx=idx,
            truck=truck,
            scenario=scenario,
            inputs=inputs,
            reg=reg,
            g_data=g.graph,
            path_cache=path_cache,
            path_lengths=path_lengths,
            edge_data_lookup=edge_data_lookup,
            rec=rec,
            rng=rng,
        ))

    env.run(until=scenario.shift_min)

    shift_h = scenario.shift_length_hours
    total_t = rec.total_tonnes
    avg_cycle = (
        sum(c.cycle_time_min for c in rec.cycles) / len(rec.cycles)
        if rec.cycles else 0.0
    )

    crusher_busy = sum(b - a for a, b in reg.busy_periods.get("crusher:D_CRUSH", []))
    crusher_util = crusher_busy / scenario.shift_min if scenario.shift_min else 0.0

    loader_util = {}
    for lid in inputs.loaders:
        key = f"loader:{lid}"
        busy = sum(b - a for a, b in reg.busy_periods.get(key, []))
        loader_util[lid] = busy / scenario.shift_min if scenario.shift_min else 0.0

    edge_util = {}
    for eid in reg.edge_capacity:
        key = f"edge:{eid}"
        busy = sum(b - a for a, b in reg.busy_periods.get(key, []))
        edge_util[eid] = busy / scenario.shift_min if scenario.shift_min else 0.0

    # truck utilisation = mean cycle_time × cycles / (truck_count × shift_min)
    if scenario.truck_count > 0 and scenario.shift_min > 0:
        truck_busy_total_min = sum(c.cycle_time_min for c in rec.cycles)
        truck_util = truck_busy_total_min / (scenario.truck_count * scenario.shift_min)
    else:
        truck_util = 0.0

    return ReplicationResult(
        scenario_id=scenario.scenario_id,
        rep_idx=rep_idx,
        random_seed=seed,
        total_tonnes_delivered=total_t,
        tonnes_per_hour=total_t / shift_h if shift_h else 0.0,
        truck_count=scenario.truck_count,
        cycles=rec.cycles,
        events=rec.events,
        loader_queue_waits_min=rec.loader_queue_waits_min,
        crusher_queue_waits_min=rec.crusher_queue_waits_min,
        crusher_utilisation=crusher_util,
        loader_utilisation=loader_util,
        edge_utilisation=edge_util,
        average_cycle_time_min=avg_cycle,
        average_truck_utilisation=truck_util,
    )


def _safe_path(g: nx.DiGraph, src: str, dst: str, loaded: bool) -> list[str]:
    """Helper: shortest_time_path that swallows NodeNotFound for missing pairs."""
    from .graph import shortest_time_path, RouteNotFound
    return shortest_time_path(g, src, dst, loaded)
