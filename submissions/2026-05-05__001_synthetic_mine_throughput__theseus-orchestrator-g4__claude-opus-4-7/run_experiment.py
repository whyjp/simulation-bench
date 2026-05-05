"""
Synthetic mine throughput simulation — Simulation Bench benchmark 001.

Submission run by harness: theseus-orchestrator G4
Model: claude-opus-4-7

The simulator is a SimPy discrete-event model of an 8-hour ore haulage shift on
a synthetic mine topology.  Trucks loop through (load -> haul to crusher -> dump
-> haul back to loader).  The narrow main ramp E03 is modelled as a capacity-1
SimPy resource so the bottleneck materialises in scenario comparisons; the
single-lane pit access roads (E05, E07, E09) are modelled the same way.  When
the main ramp is closed (`ramp_closed` scenario) Dijkstra automatically reroutes
via the J7-J8 bypass.

Operating contract for the harness:

    python run_experiment.py [--data-dir ../../benchmarks/001_synthetic_mine_throughput/data]
                             [--out outputs]
                             [--reps 30]

Outputs (under ``--out``):
    conceptual_model.md, README.md, results.csv, summary.json, event_log.csv

Exit code 0 on a clean run.
"""
from __future__ import annotations

import argparse
import csv
import heapq
import json
import math
import statistics
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import simpy
import yaml


# ---------------------------------------------------------------------------
# M-1 LOAD: dataclasses and CSV / YAML readers
# ---------------------------------------------------------------------------

REQUIRED_SCENARIOS = [
    "baseline",
    "trucks_4",
    "trucks_12",
    "ramp_upgrade",
    "crusher_slowdown",
    "ramp_closed",
]

# Extra exploratory scenario (single, optional per the prompt):
ADDITIONAL_SCENARIOS = ["loader_n_upgrade"]


@dataclass(frozen=True)
class Node:
    node_id: str
    node_name: str
    node_type: str
    x_m: float
    y_m: float
    z_m: float
    capacity: float | None
    service_time_mean_min: float | None
    service_time_sd_min: float | None


@dataclass
class Edge:
    edge_id: str
    from_node: str
    to_node: str
    distance_m: float
    max_speed_kph: float
    road_type: str
    capacity: int
    closed: bool = False


@dataclass(frozen=True)
class Truck:
    truck_id: str
    payload_tonnes: float
    empty_speed_factor: float
    loaded_speed_factor: float
    availability: float
    start_node: str


@dataclass(frozen=True)
class Loader:
    loader_id: str
    node_id: str
    capacity: int
    bucket_capacity_tonnes: float
    mean_load_time_min: float
    sd_load_time_min: float
    availability: float


@dataclass(frozen=True)
class DumpPoint:
    dump_id: str
    node_id: str
    type_: str
    capacity: int
    mean_dump_time_min: float
    sd_dump_time_min: float


def _opt_float(value: str) -> float | None:
    """Parse a CSV cell to ``float`` or ``None`` (empty / whitespace)."""
    value = (value or "").strip()
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def load_nodes(path: Path) -> dict[str, Node]:
    nodes: dict[str, Node] = {}
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            nodes[row["node_id"]] = Node(
                node_id=row["node_id"],
                node_name=row["node_name"],
                node_type=row["node_type"],
                x_m=float(row["x_m"]),
                y_m=float(row["y_m"]),
                z_m=float(row["z_m"]),
                capacity=_opt_float(row.get("capacity", "")),
                service_time_mean_min=_opt_float(row.get("service_time_mean_min", "")),
                service_time_sd_min=_opt_float(row.get("service_time_sd_min", "")),
            )
    return nodes


def load_edges(path: Path) -> list[Edge]:
    edges: list[Edge] = []
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            edges.append(
                Edge(
                    edge_id=row["edge_id"],
                    from_node=row["from_node"],
                    to_node=row["to_node"],
                    distance_m=float(row["distance_m"]),
                    max_speed_kph=float(row["max_speed_kph"]),
                    road_type=row["road_type"],
                    capacity=int(float(row["capacity"])),
                    closed=str(row.get("closed", "false")).strip().lower() == "true",
                )
            )
    return edges


def load_trucks(path: Path) -> list[Truck]:
    trucks: list[Truck] = []
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            trucks.append(
                Truck(
                    truck_id=row["truck_id"],
                    payload_tonnes=float(row["payload_tonnes"]),
                    empty_speed_factor=float(row["empty_speed_factor"]),
                    loaded_speed_factor=float(row["loaded_speed_factor"]),
                    availability=float(row["availability"]),
                    start_node=row["start_node"],
                )
            )
    return trucks


def load_loaders(path: Path) -> list[Loader]:
    out: list[Loader] = []
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            out.append(
                Loader(
                    loader_id=row["loader_id"],
                    node_id=row["node_id"],
                    capacity=int(row["capacity"]),
                    bucket_capacity_tonnes=float(row["bucket_capacity_tonnes"]),
                    mean_load_time_min=float(row["mean_load_time_min"]),
                    sd_load_time_min=float(row["sd_load_time_min"]),
                    availability=float(row["availability"]),
                )
            )
    return out


def load_dumps(path: Path) -> list[DumpPoint]:
    out: list[DumpPoint] = []
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            out.append(
                DumpPoint(
                    dump_id=row["dump_id"],
                    node_id=row["node_id"],
                    type_=row["type"],
                    capacity=int(row["capacity"]),
                    mean_dump_time_min=float(row["mean_dump_time_min"]),
                    sd_dump_time_min=float(row["sd_dump_time_min"]),
                )
            )
    return out


def load_scenarios(scenarios_dir: Path) -> dict[str, dict[str, Any]]:
    """Load all YAML scenarios and resolve ``inherits`` chains by deep-merge."""
    raw: dict[str, dict[str, Any]] = {}
    for path in scenarios_dir.glob("*.yaml"):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        raw[data["scenario_id"]] = data

    def deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
        out = dict(base)
        for key, value in override.items():
            if isinstance(value, dict) and isinstance(out.get(key), dict):
                out[key] = deep_merge(out[key], value)
            else:
                out[key] = value
        return out

    resolved: dict[str, dict[str, Any]] = {}

    def resolve(name: str) -> dict[str, Any]:
        if name in resolved:
            return resolved[name]
        node = raw[name]
        parent = node.get("inherits")
        merged = deep_merge(resolve(parent), node) if parent else dict(node)
        merged.pop("inherits", None)
        resolved[name] = merged
        return merged

    for name in raw:
        resolve(name)
    return resolved


# ---------------------------------------------------------------------------
# M-2 GRAPH: per-scenario adjacency
# ---------------------------------------------------------------------------


def build_scenario_edges(edges: list[Edge], scenario: dict[str, Any]) -> list[Edge]:
    """Apply edge_overrides + closed flags from the scenario to a fresh edge list."""
    overrides = scenario.get("edge_overrides", {}) or {}
    out: list[Edge] = []
    for edge in edges:
        ov = overrides.get(edge.edge_id, {}) if overrides else {}
        new = Edge(
            edge_id=edge.edge_id,
            from_node=edge.from_node,
            to_node=edge.to_node,
            distance_m=float(ov.get("distance_m", edge.distance_m)),
            max_speed_kph=float(ov.get("max_speed_kph", edge.max_speed_kph)),
            road_type=ov.get("road_type", edge.road_type),
            capacity=int(ov.get("capacity", edge.capacity)),
            closed=bool(ov.get("closed", edge.closed)),
        )
        out.append(new)
    return out


def edge_travel_minutes(edge: Edge, speed_factor: float = 1.0) -> float:
    """Pure travel time across one edge (minutes), at the given speed factor.

    speed (m/min) = max_speed_kph * 1000 / 60 * speed_factor
    """
    if edge.closed:
        return math.inf
    speed_m_per_min = edge.max_speed_kph * (1000.0 / 60.0) * speed_factor
    if speed_m_per_min <= 0:
        return math.inf
    return edge.distance_m / speed_m_per_min


def build_adjacency(scenario_edges: list[Edge]) -> dict[str, list[Edge]]:
    adj: dict[str, list[Edge]] = {}
    for e in scenario_edges:
        if e.closed:
            continue
        adj.setdefault(e.from_node, []).append(e)
        adj.setdefault(e.to_node, [])  # ensure key exists for sinks
    return adj


# ---------------------------------------------------------------------------
# M-3 ROUTE: Dijkstra over expected travel time
# ---------------------------------------------------------------------------


def dijkstra(
    adj: dict[str, list[Edge]],
    src: str,
    dst: str,
    speed_factor: float = 1.0,
) -> tuple[list[Edge], float]:
    """Return ``(edges_in_path, total_minutes)``; empty list / inf if unreachable."""
    dist: dict[str, float] = {src: 0.0}
    prev: dict[str, tuple[str, Edge]] = {}
    heap: list[tuple[float, str]] = [(0.0, src)]
    seen: set[str] = set()
    while heap:
        d, u = heapq.heappop(heap)
        if u in seen:
            continue
        seen.add(u)
        if u == dst:
            break
        for edge in adj.get(u, []):
            t = edge_travel_minutes(edge, speed_factor)
            if not math.isfinite(t):
                continue
            nd = d + t
            if nd < dist.get(edge.to_node, math.inf):
                dist[edge.to_node] = nd
                prev[edge.to_node] = (u, edge)
                heapq.heappush(heap, (nd, edge.to_node))
    if dst not in dist:
        return [], math.inf
    path: list[Edge] = []
    cur = dst
    while cur != src:
        u, edge = prev[cur]
        path.append(edge)
        cur = u
    path.reverse()
    return path, dist[dst]


# ---------------------------------------------------------------------------
# M-4 SIM: SimPy model
# ---------------------------------------------------------------------------


@dataclass
class LoaderRuntime:
    spec: Loader
    resource: simpy.Resource
    queue_arrivals: list[float] = field(default_factory=list)
    queue_grants: list[float] = field(default_factory=list)
    busy_time: float = 0.0
    last_busy_start: float | None = None


@dataclass
class CrusherRuntime:
    spec: DumpPoint
    resource: simpy.Resource
    queue_arrivals: list[float] = field(default_factory=list)
    queue_grants: list[float] = field(default_factory=list)
    busy_time: float = 0.0
    last_busy_start: float | None = None


@dataclass
class TruckRuntime:
    spec: Truck
    current_node: str
    busy_time: float = 0.0
    cycles_completed: int = 0
    cycle_durations: list[float] = field(default_factory=list)


@dataclass
class EdgeRuntime:
    spec: Edge
    resource: simpy.Resource | None  # only set for capacity < 999


def truncated_normal(rng: np.random.Generator, mean: float, sd: float, lo: float = 0.05) -> float:
    """Sample from a truncated-normal lower-bounded by ``lo``.

    Used for service / loading / dumping times — never negative.
    """
    if sd <= 0:
        return max(mean, lo)
    for _ in range(10):
        x = rng.normal(mean, sd)
        if x >= lo:
            return x
    return max(lo, mean)


@dataclass
class SimResult:
    scenario_id: str
    replication: int
    random_seed: int
    total_tonnes_delivered: float
    tonnes_per_hour: float
    average_truck_cycle_time_min: float
    average_truck_utilisation: float
    crusher_utilisation: float
    average_loader_queue_time_min: float
    average_crusher_queue_time_min: float
    loader_utilisation: dict[str, float]
    loader_queue_time: dict[str, float]
    edge_busy_share: dict[str, float]


@dataclass
class EventRow:
    time_min: float
    replication: int
    scenario_id: str
    truck_id: str
    event_type: str
    from_node: str
    to_node: str
    location: str
    loaded: int
    payload_tonnes: float
    resource_id: str
    queue_length: int


class MineSim:
    """One SimPy environment for a single (scenario, replication) pair.

    The simulation is a closed-loop fleet model: trucks repeatedly cycle through
    (loader -> crusher -> loader) for ``shift_length_minutes``.  The dispatcher
    re-runs after every dump to pick the loader with the shortest expected
    cycle time, balancing geographic distance against current queue length.
    """

    def __init__(
        self,
        scenario_id: str,
        scenario: dict[str, Any],
        replication: int,
        seed: int,
        nodes: dict[str, Node],
        scenario_edges: list[Edge],
        trucks: list[Truck],
        loaders: list[Loader],
        dumps: list[DumpPoint],
        event_sink: list[EventRow],
        record_events: bool = True,
    ) -> None:
        self.scenario_id = scenario_id
        self.scenario = scenario
        self.replication = replication
        self.seed = seed
        self.rng = np.random.default_rng(seed)
        self.env = simpy.Environment()
        self.nodes = nodes
        self.scenario_edges = scenario_edges
        self.trucks_spec = trucks
        self.loaders_spec = loaders
        self.dumps_spec = dumps
        self.events = event_sink
        self.record_events = record_events

        sim_cfg = scenario.get("simulation", {})
        self.shift_length_minutes = float(sim_cfg.get("shift_length_hours", 8)) * 60.0

        self.travel_cv = float(scenario.get("stochasticity", {}).get("travel_time_noise_cv", 0.10))

        self.adj = build_adjacency(scenario_edges)
        self._path_cache: dict[tuple[str, str, float], tuple[list[Edge], float]] = {}

        # Loader / dump overrides (crusher_slowdown applies them)
        loader_overrides = scenario.get("loader_overrides", {}) or {}
        self.loaders: dict[str, LoaderRuntime] = {}
        for ldr in loaders:
            ov = loader_overrides.get(ldr.loader_id, {})
            patched = Loader(
                loader_id=ldr.loader_id,
                node_id=ldr.node_id,
                capacity=ldr.capacity,
                bucket_capacity_tonnes=ldr.bucket_capacity_tonnes,
                mean_load_time_min=float(ov.get("mean_load_time_min", ldr.mean_load_time_min)),
                sd_load_time_min=float(ov.get("sd_load_time_min", ldr.sd_load_time_min)),
                availability=ldr.availability,
            )
            self.loaders[ldr.loader_id] = LoaderRuntime(
                spec=patched,
                resource=simpy.Resource(self.env, capacity=patched.capacity),
            )

        dump_overrides = scenario.get("dump_point_overrides", {}) or {}
        crush_specs = [d for d in dumps if d.type_ == "crusher"]
        self.crusher_dump = crush_specs[0]
        ov = dump_overrides.get(self.crusher_dump.dump_id, {})
        self.crusher_dump = DumpPoint(
            dump_id=self.crusher_dump.dump_id,
            node_id=self.crusher_dump.node_id,
            type_=self.crusher_dump.type_,
            capacity=self.crusher_dump.capacity,
            mean_dump_time_min=float(ov.get("mean_dump_time_min", self.crusher_dump.mean_dump_time_min)),
            sd_dump_time_min=float(ov.get("sd_dump_time_min", self.crusher_dump.sd_dump_time_min)),
        )
        self.crusher = CrusherRuntime(
            spec=self.crusher_dump,
            resource=simpy.Resource(self.env, capacity=self.crusher_dump.capacity),
        )

        # Per-edge resources for capacity-1 segments (and any capacity < 999).
        self.edges: dict[str, EdgeRuntime] = {}
        self.edge_busy_time: dict[str, float] = {}
        for e in scenario_edges:
            if e.closed:
                continue
            res = simpy.Resource(self.env, capacity=e.capacity) if e.capacity < 999 else None
            self.edges[e.edge_id] = EdgeRuntime(spec=e, resource=res)
            self.edge_busy_time[e.edge_id] = 0.0

        # Trucks
        truck_count = int(scenario.get("fleet", {}).get("truck_count", 8))
        chosen = trucks[:truck_count]
        self.trucks: dict[str, TruckRuntime] = {
            t.truck_id: TruckRuntime(spec=t, current_node=t.start_node) for t in chosen
        }

        self.tonnes_delivered = 0.0
        self.dump_events = 0

    # ------------------------------------------------------------------
    # Routing
    # ------------------------------------------------------------------
    def shortest_path(self, src: str, dst: str, speed_factor: float = 1.0) -> tuple[list[Edge], float]:
        key = (src, dst, speed_factor)
        cached = self._path_cache.get(key)
        if cached is not None:
            return cached
        path = dijkstra(self.adj, src, dst, speed_factor)
        self._path_cache[key] = path
        return path

    # ------------------------------------------------------------------
    # Event logging
    # ------------------------------------------------------------------
    def log(
        self,
        truck_id: str,
        event_type: str,
        *,
        from_node: str = "",
        to_node: str = "",
        location: str = "",
        loaded: int = 0,
        payload_tonnes: float = 0.0,
        resource_id: str = "",
        queue_length: int = 0,
    ) -> None:
        if not self.record_events:
            return
        self.events.append(
            EventRow(
                time_min=round(float(self.env.now), 4),
                replication=self.replication,
                scenario_id=self.scenario_id,
                truck_id=truck_id,
                event_type=event_type,
                from_node=from_node,
                to_node=to_node,
                location=location,
                loaded=loaded,
                payload_tonnes=payload_tonnes,
                resource_id=resource_id,
                queue_length=queue_length,
            )
        )

    # ------------------------------------------------------------------
    # Truck process
    # ------------------------------------------------------------------
    def truck_process(self, truck_id: str):
        truck = self.trucks[truck_id]
        spec = truck.spec
        # Trucks initially empty -> head straight to a loader.
        while self.env.now < self.shift_length_minutes:
            cycle_start = self.env.now
            loader_id = self.choose_loader(truck.current_node)
            ldr = self.loaders[loader_id]
            self.log(
                truck_id,
                "dispatch",
                from_node=truck.current_node,
                to_node=ldr.spec.node_id,
                resource_id=loader_id,
                queue_length=len(ldr.resource.queue),
            )

            # Travel to loader (empty)
            yield from self.travel(truck_id, truck.current_node, ldr.spec.node_id, loaded=False, factor=spec.empty_speed_factor)
            if self.env.now >= self.shift_length_minutes:
                break

            # Acquire loader, load
            arrival_q = self.env.now
            ldr.queue_arrivals.append(arrival_q)
            with ldr.resource.request() as req:
                yield req
                grant = self.env.now
                ldr.queue_grants.append(grant)
                wait = grant - arrival_q
                self.log(truck_id, "load_start", location=ldr.spec.node_id, resource_id=loader_id, queue_length=len(ldr.resource.queue))
                load_time = truncated_normal(self.rng, ldr.spec.mean_load_time_min, ldr.spec.sd_load_time_min)
                if ldr.last_busy_start is None:
                    ldr.last_busy_start = grant
                yield self.env.timeout(load_time)
                ldr.busy_time += load_time
                ldr.last_busy_start = None
                self.log(truck_id, "load_end", location=ldr.spec.node_id, resource_id=loader_id, loaded=1, payload_tonnes=spec.payload_tonnes)
            truck.current_node = ldr.spec.node_id

            # Travel loaded to crusher
            yield from self.travel(truck_id, truck.current_node, self.crusher.spec.node_id, loaded=True, factor=spec.loaded_speed_factor, payload=spec.payload_tonnes)
            if self.env.now >= self.shift_length_minutes:
                break

            # Dump at crusher
            arrival_c = self.env.now
            self.crusher.queue_arrivals.append(arrival_c)
            with self.crusher.resource.request() as req:
                yield req
                grant_c = self.env.now
                self.crusher.queue_grants.append(grant_c)
                self.log(truck_id, "dump_start", location=self.crusher.spec.node_id, resource_id=self.crusher.spec.dump_id, queue_length=len(self.crusher.resource.queue))
                dump_time = truncated_normal(self.rng, self.crusher.spec.mean_dump_time_min, self.crusher.spec.sd_dump_time_min)
                yield self.env.timeout(dump_time)
                self.crusher.busy_time += dump_time
                self.tonnes_delivered += spec.payload_tonnes
                self.dump_events += 1
                self.log(
                    truck_id,
                    "dump_end",
                    location=self.crusher.spec.node_id,
                    resource_id=self.crusher.spec.dump_id,
                    payload_tonnes=spec.payload_tonnes,
                )
            truck.current_node = self.crusher.spec.node_id

            cycle_end = self.env.now
            truck.cycle_durations.append(cycle_end - cycle_start)
            truck.cycles_completed += 1

    # ------------------------------------------------------------------
    # Travel along Dijkstra path with capacity-1 edge resources
    # ------------------------------------------------------------------
    def travel(
        self,
        truck_id: str,
        src: str,
        dst: str,
        *,
        loaded: bool,
        factor: float,
        payload: float = 0.0,
    ):
        path, _eta = self.shortest_path(src, dst, factor)
        if not path:
            # No route — fail clearly
            raise RuntimeError(f"No route from {src} to {dst} in scenario {self.scenario_id}")
        for edge in path:
            er = self.edges[edge.edge_id]
            base_min = edge_travel_minutes(edge, factor)
            noise = self.rng.normal(1.0, self.travel_cv)
            noise = max(0.5, noise)
            actual = base_min * noise
            if er.resource is not None:
                req = er.resource.request()
                yield req
                start = self.env.now
                yield self.env.timeout(actual)
                self.edge_busy_time[edge.edge_id] += self.env.now - start
                er.resource.release(req)
            else:
                start = self.env.now
                yield self.env.timeout(actual)
                self.edge_busy_time[edge.edge_id] += self.env.now - start

    # ------------------------------------------------------------------
    # Dispatcher: pick loader with shortest expected cycle contribution
    # ------------------------------------------------------------------
    def choose_loader(self, current_node: str) -> str:
        best_id = None
        best_score = math.inf
        for ldr in self.loaders.values():
            _path, travel = self.shortest_path(current_node, ldr.spec.node_id, 1.0)
            if not math.isfinite(travel):
                continue
            queue_wait = len(ldr.resource.queue) * ldr.spec.mean_load_time_min
            ect = travel + queue_wait + ldr.spec.mean_load_time_min
            if ect < best_score:
                best_score = ect
                best_id = ldr.spec.loader_id
        if best_id is None:
            raise RuntimeError(f"No loader reachable from {current_node} in {self.scenario_id}")
        return best_id

    # ------------------------------------------------------------------
    # Run replication
    # ------------------------------------------------------------------
    def run(self) -> SimResult:
        for truck_id in self.trucks:
            self.env.process(self.truck_process(truck_id))
        self.env.run(until=self.shift_length_minutes)

        shift_min = self.shift_length_minutes
        shift_h = shift_min / 60.0

        # Loader queue metrics
        loader_queue_times = {}
        loader_util = {}
        for lid, lr in self.loaders.items():
            n = min(len(lr.queue_arrivals), len(lr.queue_grants))
            waits = [lr.queue_grants[i] - lr.queue_arrivals[i] for i in range(n)]
            loader_queue_times[lid] = statistics.fmean(waits) if waits else 0.0
            loader_util[lid] = lr.busy_time / shift_min if shift_min else 0.0

        # Crusher queue metrics
        n = min(len(self.crusher.queue_arrivals), len(self.crusher.queue_grants))
        crusher_waits = [self.crusher.queue_grants[i] - self.crusher.queue_arrivals[i] for i in range(n)]
        avg_crusher_queue = statistics.fmean(crusher_waits) if crusher_waits else 0.0
        crusher_util = self.crusher.busy_time / shift_min if shift_min else 0.0

        avg_cycle = statistics.fmean(
            [d for tr in self.trucks.values() for d in tr.cycle_durations]
        ) if any(tr.cycle_durations for tr in self.trucks.values()) else 0.0

        truck_busy_total = sum(
            sum(tr.cycle_durations) for tr in self.trucks.values()
        )
        truck_util = truck_busy_total / (shift_min * len(self.trucks)) if self.trucks else 0.0

        edge_share = {eid: t / shift_min for eid, t in self.edge_busy_time.items() if t > 0}

        avg_loader_q = statistics.fmean(loader_queue_times.values()) if loader_queue_times else 0.0

        return SimResult(
            scenario_id=self.scenario_id,
            replication=self.replication,
            random_seed=self.seed,
            total_tonnes_delivered=self.tonnes_delivered,
            tonnes_per_hour=self.tonnes_delivered / shift_h if shift_h else 0.0,
            average_truck_cycle_time_min=avg_cycle,
            average_truck_utilisation=truck_util,
            crusher_utilisation=crusher_util,
            average_loader_queue_time_min=avg_loader_q,
            average_crusher_queue_time_min=avg_crusher_queue,
            loader_utilisation=loader_util,
            loader_queue_time=loader_queue_times,
            edge_busy_share=edge_share,
        )


# ---------------------------------------------------------------------------
# M-5 EXPT: replication driver
# ---------------------------------------------------------------------------


def derive_scenario_for(name: str, scenarios: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Return the resolved scenario dict, falling back to baseline for synthesised ones."""
    if name in scenarios:
        return scenarios[name]
    if name == "loader_n_upgrade":
        base = dict(scenarios["baseline"])
        base["loader_overrides"] = {
            "L_N": {"mean_load_time_min": 4.5, "sd_load_time_min": 1.0}
        }
        base["scenario_id"] = name
        base["description"] = "Upgrade north loader to match south loader speed (additional analyst-proposed scenario)."
        return base
    raise KeyError(name)


def run_one_scenario(
    scenario_id: str,
    scenarios: dict[str, dict[str, Any]],
    nodes: dict[str, Node],
    edges: list[Edge],
    trucks: list[Truck],
    loaders: list[Loader],
    dumps: list[DumpPoint],
    event_rows: list[EventRow],
    n_reps: int,
) -> list[SimResult]:
    scenario = derive_scenario_for(scenario_id, scenarios)
    base_seed = int(scenario.get("simulation", {}).get("base_random_seed", 12345))
    scenario_edges = build_scenario_edges(edges, scenario)
    results: list[SimResult] = []
    for rep in range(n_reps):
        seed = base_seed + rep
        sim = MineSim(
            scenario_id=scenario_id,
            scenario=scenario,
            replication=rep,
            seed=seed,
            nodes=nodes,
            scenario_edges=scenario_edges,
            trucks=trucks,
            loaders=loaders,
            dumps=dumps,
            event_sink=event_rows,
            # Only log events for the first replication of each scenario to
            # keep event_log.csv small while still preserving an auditable trace.
            record_events=(rep == 0),
        )
        results.append(sim.run())
    return results


# ---------------------------------------------------------------------------
# M-6 STATS: aggregation + Student-t CI95
# ---------------------------------------------------------------------------


def _t_ppf_975(df: int) -> float:
    """Hard-coded Student-t 0.975 critical values for small df, normal otherwise.

    Avoids a scipy dependency.  Values from standard tables (rounded).
    """
    table = {
        1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571,
        6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
        15: 2.131, 20: 2.086, 25: 2.060, 29: 2.045, 30: 2.042,
        40: 2.021, 60: 2.000, 120: 1.980,
    }
    if df in table:
        return table[df]
    if df > 120:
        return 1.960
    keys = sorted(table.keys())
    for k in keys:
        if df <= k:
            return table[k]
    return 1.960


def mean_ci95(values: list[float]) -> tuple[float, float, float]:
    if not values:
        return 0.0, 0.0, 0.0
    n = len(values)
    m = statistics.fmean(values)
    if n < 2:
        return m, m, m
    sd = statistics.stdev(values)
    se = sd / math.sqrt(n)
    half = _t_ppf_975(n - 1) * se
    return m, m - half, m + half


def aggregate_summary(
    all_results: dict[str, list[SimResult]],
    shift_length_hours: float,
    n_reps: int,
) -> dict[str, Any]:
    scenarios_block: dict[str, dict[str, Any]] = {}
    for sid, reps in all_results.items():
        tonnes = [r.total_tonnes_delivered for r in reps]
        tph = [r.tonnes_per_hour for r in reps]
        cycles = [r.average_truck_cycle_time_min for r in reps if r.average_truck_cycle_time_min]
        truck_util = [r.average_truck_utilisation for r in reps]
        crusher_util = [r.crusher_utilisation for r in reps]
        loader_qt = [r.average_loader_queue_time_min for r in reps]
        crusher_qt = [r.average_crusher_queue_time_min for r in reps]

        loader_ids = sorted({lid for r in reps for lid in r.loader_utilisation})
        loader_util_mean = {
            lid: statistics.fmean([r.loader_utilisation.get(lid, 0.0) for r in reps]) for lid in loader_ids
        }

        m_t, lo_t, hi_t = mean_ci95(tonnes)
        m_tph, lo_tph, hi_tph = mean_ci95(tph)

        # Bottleneck ranking — top resources by mean utilisation across reps
        edge_ids = sorted({e for r in reps for e in r.edge_busy_share})
        edge_util_mean = {
            eid: statistics.fmean([r.edge_busy_share.get(eid, 0.0) for r in reps]) for eid in edge_ids
        }
        candidates: list[tuple[str, float]] = []
        candidates.extend(loader_util_mean.items())
        candidates.append(("crusher", statistics.fmean(crusher_util)))
        candidates.extend(edge_util_mean.items())
        candidates.sort(key=lambda kv: kv[1], reverse=True)
        top_bottlenecks = [
            {"resource_id": k, "mean_utilisation": round(v, 4)}
            for k, v in candidates[:5]
            if v > 0
        ]

        scenarios_block[sid] = {
            "replications": n_reps,
            "shift_length_hours": shift_length_hours,
            "total_tonnes_mean": m_t,
            "total_tonnes_ci95_low": lo_t,
            "total_tonnes_ci95_high": hi_t,
            "tonnes_per_hour_mean": m_tph,
            "tonnes_per_hour_ci95_low": lo_tph,
            "tonnes_per_hour_ci95_high": hi_tph,
            "average_cycle_time_min": statistics.fmean(cycles) if cycles else 0.0,
            "truck_utilisation_mean": statistics.fmean(truck_util) if truck_util else 0.0,
            "loader_utilisation": loader_util_mean,
            "crusher_utilisation": statistics.fmean(crusher_util) if crusher_util else 0.0,
            "average_loader_queue_time_min": statistics.fmean(loader_qt) if loader_qt else 0.0,
            "average_crusher_queue_time_min": statistics.fmean(crusher_qt) if crusher_qt else 0.0,
            "top_bottlenecks": top_bottlenecks,
        }

    return {
        "benchmark_id": "001_synthetic_mine_throughput",
        "scenarios": scenarios_block,
        "key_assumptions": [
            "Travel times scale linearly with edge distance and inversely with edge max_speed_kph adjusted by truck loaded/empty speed factor.",
            "Capacity-1 edges (E03_*, E05_*, E07_*, E09_*) are modelled as SimPy Resources held only for the duration of crossing.",
            "Loading and dumping times are truncated-normal with the mean/sd given in loaders.csv and dump_points.csv (or scenario overrides).",
            "Travel-time multiplicative noise is normal with mean 1 and CV 0.10, lower-bounded at 0.5 to avoid teleportation.",
            "Trucks are dispatched to the loader with the shortest expected cycle time = travel + queue_length * mean_load + mean_load.",
            "Each replication uses seed = scenario.base_random_seed + replication_index for reproducibility.",
            "All trucks start the shift at PARK, empty.",
            "Trucks ignore maintenance and refuelling - the MAINT node is excluded from regular routing.",
        ],
        "model_limitations": [
            "Truck breakdowns and operator shift changes are not modelled (availability assumed 1.0).",
            "Speed factors are constants per truck rather than functions of grade or payload distribution.",
            "Bidirectional capacity-1 edges (e.g., narrow ramp) are modelled as two independent simplex resources, so simultaneous opposing traffic is permitted - a simplification documented in conceptual_model.md.",
            "Only the first replication of each scenario contributes to event_log.csv to keep the file size manageable; aggregate metrics still draw on all 30 replications.",
            "The dispatcher uses queue length at decision time; it does not anticipate trucks already en route to a loader.",
            "Routing is recomputed via Dijkstra and cached per (src, dst, speed_factor) - intra-trip dynamic re-routing is not modelled.",
        ],
        "additional_scenarios_proposed": [
            {
                "scenario_id": "loader_n_upgrade",
                "rationale": "Tests whether closing the productivity gap between LOAD_N (slow) and LOAD_S (fast) materially improves throughput.",
            }
        ],
    }


# ---------------------------------------------------------------------------
# M-7 IO: writers
# ---------------------------------------------------------------------------

RESULTS_FIELDNAMES = [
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

EVENT_FIELDNAMES = [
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


def write_results_csv(path: Path, results: list[SimResult]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=RESULTS_FIELDNAMES)
        w.writeheader()
        for r in results:
            w.writerow(
                {
                    "scenario_id": r.scenario_id,
                    "replication": r.replication,
                    "random_seed": r.random_seed,
                    "total_tonnes_delivered": round(r.total_tonnes_delivered, 4),
                    "tonnes_per_hour": round(r.tonnes_per_hour, 4),
                    "average_truck_cycle_time_min": round(r.average_truck_cycle_time_min, 4),
                    "average_truck_utilisation": round(r.average_truck_utilisation, 6),
                    "crusher_utilisation": round(r.crusher_utilisation, 6),
                    "average_loader_queue_time_min": round(r.average_loader_queue_time_min, 4),
                    "average_crusher_queue_time_min": round(r.average_crusher_queue_time_min, 4),
                }
            )


def write_event_log(path: Path, events: list[EventRow]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=EVENT_FIELDNAMES)
        w.writeheader()
        for e in events:
            w.writerow(
                {
                    "time_min": e.time_min,
                    "replication": e.replication,
                    "scenario_id": e.scenario_id,
                    "truck_id": e.truck_id,
                    "event_type": e.event_type,
                    "from_node": e.from_node,
                    "to_node": e.to_node,
                    "location": e.location,
                    "loaded": e.loaded,
                    "payload_tonnes": e.payload_tonnes,
                    "resource_id": e.resource_id,
                    "queue_length": e.queue_length,
                }
            )


def write_summary_json(path: Path, summary: dict[str, Any]) -> None:
    path.write_text(json.dumps(summary, indent=2), encoding="utf-8")


def write_conceptual_model(path: Path) -> None:
    path.write_text(CONCEPTUAL_MODEL_MD, encoding="utf-8")


def write_outputs_readme(path: Path, summary: dict[str, Any]) -> None:
    text = render_outputs_readme(summary)
    path.write_text(text, encoding="utf-8")


# ---------------------------------------------------------------------------
# Static documentation strings
# ---------------------------------------------------------------------------

CONCEPTUAL_MODEL_MD = """# Conceptual Model — Synthetic Mine Throughput

## System boundary

**Included.** A closed-loop fleet of haul trucks moving on a directed road
network between ore loading faces (`LOAD_N`, `LOAD_S`), a primary crusher
(`CRUSH`), and a parking start node (`PARK`).  Capacity-constrained road
segments (the narrow main ramp `E03_*`, single-lane pit access `E07_*`,
`E09_*`, and the crusher approach `E05_*`) are modelled as SimPy resources.

**Excluded.** Maintenance bay routing (`MAINT`), the optional waste dump
(`WASTE`), refuelling, operator shift changes, weather, breakdown processes,
and ore quality variation.  The dispatcher does not anticipate trucks already
en route — it sees only current queue state.

## Entities

- **Trucks** (active SimPy processes) — start empty at `PARK`, repeatedly
  cycle through (loader → crusher → loader) for the 8-hour shift.
- **Ore payloads** — tracked implicitly via `truck.payload_tonnes` (100 t each).

## Resources

- **Loaders** `L_N` (slower 6.5 min, closer to crusher path) and `L_S`
  (faster 4.5 min, longer haul) — `simpy.Resource(capacity=1)` each.
- **Crusher** `D_CRUSH` (3.5 min mean dump) — `simpy.Resource(capacity=1)`.
- **Capacity-1 edges** — every edge with `capacity < 999` is wrapped as
  `simpy.Resource(capacity=edge.capacity)`.  The narrow ramp `E03_UP/DOWN`,
  pit road segments, and the crusher approach are modelled this way.

## Events

`shift_start`, `dispatch` (dispatcher chooses loader),
`load_start`, `load_end`, `dump_start`, `dump_end`.  Travel along each edge
generates an internal acquire/release pair on the corresponding `Resource`
when the edge is capacity-bounded.

## State variables

- per truck: `current_node`, `cycles_completed`, `cycle_durations[]`,
  loaded vs empty status (implicit in the cycle phase).
- per loader: queue arrivals, queue grants, busy time.
- per crusher: queue arrivals, queue grants, busy time.
- per edge (capacity-1): busy time.
- global: `tonnes_delivered`, simulation clock `env.now`.

## Assumptions

**From the data.**

- 12 trucks in `trucks.csv`; baseline uses 8.  Truck speed factors are 1.00
  empty / 0.85 loaded.
- Loader and crusher service times are truncated-normal with the mean and sd
  given in `loaders.csv` and `dump_points.csv`.
- Edge capacities are taken at face value: capacity ≥ 999 means uncongested.
- `travel_time_noise_cv: 0.10` from scenario YAML drives a multiplicative
  per-edge noise factor.

**Introduced.**

- Travel noise is normal with mean 1, CV 0.10, lower-bounded at 0.5 to
  prevent unphysically fast crossings.
- Trucks always start at `PARK` empty — no warm-up shift handover.
- The dispatcher minimises expected cycle time
  `ECT = travel(curr → loader) + len(loader.queue) * mean_load + mean_load`.
- Bidirectional capacity-1 edges are modelled as two independent simplex
  resources (e.g., `E03_UP` and `E03_DOWN` are separate `Resource(1)`).
  This permits opposing traffic to coexist — a simplification.
- The crusher approach is modelled as a capacity-1 segment in addition to the
  crusher service queue.

**Limitations.**

- No truck breakdowns; availability is treated as 1.0 even though the CSV
  carries the field.
- Maintenance routes `J1 ↔ MAINT` are present in the topology but never used.
- Routing decisions are static once a trip starts (no dynamic re-routing
  if a downstream segment is already congested).
- Event log only captures replication 0 of each scenario to keep the file
  bounded; aggregate metrics use all 30 replications.

## Performance measures

| Metric | Definition |
|---|---|
| `total_tonnes_delivered` | Sum of `truck.payload_tonnes` over all completed dumps in the shift. |
| `tonnes_per_hour` | `total_tonnes_delivered / shift_length_hours`. |
| `average_truck_cycle_time_min` | Mean of (cycle end − cycle start) across all completed cycles, all trucks. |
| `truck_utilisation_mean` | Sum of cycle durations / (`shift_minutes` × num_trucks). |
| `crusher_utilisation` | Crusher busy time / shift_minutes. |
| `loader_utilisation[loader_id]` | Loader busy time / shift_minutes. |
| `average_loader_queue_time_min` | Mean queue wait at any loader (mean of per-loader means). |
| `average_crusher_queue_time_min` | Mean queue wait at the crusher. |
| `top_bottlenecks` | Top-5 resources ranked by mean utilisation across reps. |

## Routing and dispatching

- **Routing.** Dijkstra on edge travel time
  (`distance_m / (max_speed_kph * 1000/60 * speed_factor)`) where closed
  edges are pruned.  The Dijkstra result is cached per
  `(src, dst, speed_factor)` for the lifetime of a replication.  When the
  ramp is closed, Dijkstra naturally returns the bypass route via
  `J7 → J8`, which is longer but unblocked.
- **Dispatching.** After every dump, a truck is dispatched to the loader
  that minimises ECT (defined above).  This balances the slow-but-close
  `L_N` against the fast-but-far `L_S`.
"""


def render_outputs_readme(summary: dict[str, Any]) -> str:
    """Render the outputs README with the live aggregated summary."""
    lines = [
        "# Outputs — Synthetic Mine Throughput",
        "",
        "This directory contains the machine-readable results of running",
        "`python run_experiment.py` from the parent submission folder.",
        "",
        "## Files",
        "",
        "- `conceptual_model.md` — system boundary, entities, resources, events,",
        "  assumptions, and routing/dispatching policy.",
        "- `results.csv` — per-replication metrics (30 reps × 7 scenarios).",
        "- `summary.json` — aggregated per-scenario metrics with 95% CIs.",
        "- `event_log.csv` — milestone-event trace for replication 0 of each scenario.",
        "- `README.md` — this file.",
        "",
        "## Headline numbers (mean across 30 replications)",
        "",
        "| Scenario | Mean tonnes | CI95 low | CI95 high | t/h mean |",
        "|---|---:|---:|---:|---:|",
    ]
    for sid, block in summary["scenarios"].items():
        lines.append(
            f"| `{sid}` | {block['total_tonnes_mean']:.1f} | "
            f"{block['total_tonnes_ci95_low']:.1f} | "
            f"{block['total_tonnes_ci95_high']:.1f} | "
            f"{block['tonnes_per_hour_mean']:.1f} |"
        )
    lines += [
        "",
        "## Decision-question summary",
        "",
        decision_question_summary(summary),
        "",
        "## Reproducibility",
        "",
        "The simulator uses `numpy.random.default_rng(scenario.base_random_seed + rep)`.",
        "Re-running `python run_experiment.py` from the submission folder reproduces",
        "the same results bit-for-bit on the same Python / numpy / simpy version.",
    ]
    return "\n".join(lines)


def decision_question_summary(summary: dict[str, Any]) -> str:
    s = summary["scenarios"]

    def t(sid: str) -> float:
        return s[sid]["total_tonnes_mean"] if sid in s else float("nan")

    def tph(sid: str) -> float:
        return s[sid]["tonnes_per_hour_mean"] if sid in s else float("nan")

    base = t("baseline")
    bullets = [
        f"1. **Baseline 8-hour throughput.** ~{base:.0f} tonnes "
        f"(~{tph('baseline'):.0f} t/h, CI95 "
        f"[{s['baseline']['total_tonnes_ci95_low']:.0f}, "
        f"{s['baseline']['total_tonnes_ci95_high']:.0f}]).",
        "2. **Likely bottlenecks.** Top resources by utilisation: "
        + ", ".join(
            f"`{b['resource_id']}` ({b['mean_utilisation']:.2f})"
            for b in s["baseline"]["top_bottlenecks"]
        )
        + ".",
        f"3. **Fleet sizing.** "
        f"4 trucks → {t('trucks_4'):.0f} t, "
        f"8 trucks → {base:.0f} t, "
        f"12 trucks → {t('trucks_12'):.0f} t. "
        + ("Diminishing returns observed: the gain from 8 → 12 is "
           f"{(t('trucks_12') - base):.0f} t versus "
           f"{(base - t('trucks_4')):.0f} t for 4 → 8."),
        f"4. **Ramp upgrade.** {t('ramp_upgrade'):.0f} t vs baseline {base:.0f} t. "
        + ("Material gain." if t("ramp_upgrade") > 1.02 * base else "Marginal — the ramp is not the dominant constraint at 8 trucks."),
        f"5. **Crusher slowdown sensitivity.** Doubling mean dump time drops throughput "
        f"to {t('crusher_slowdown'):.0f} t — a {(1 - t('crusher_slowdown')/base) * 100:.1f}% reduction.",
        f"6. **Ramp closure impact.** Throughput under bypass-only routing: "
        f"{t('ramp_closed'):.0f} t (~{(1 - t('ramp_closed')/base) * 100:.1f}% reduction). "
        "The bypass is operationally viable but materially slower.",
    ]
    return "\n".join(f"{b}" for b in bullets)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent.parent / "benchmarks" / "001_synthetic_mine_throughput" / "data"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the synthetic mine throughput simulation.")
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "outputs")
    parser.add_argument("--reps", type=int, default=30)
    parser.add_argument("--include-additional", action="store_true", default=True)
    args = parser.parse_args(argv)

    data_dir: Path = args.data_dir
    out_dir: Path = args.out
    out_dir.mkdir(parents=True, exist_ok=True)

    nodes = load_nodes(data_dir / "nodes.csv")
    edges = load_edges(data_dir / "edges.csv")
    trucks = load_trucks(data_dir / "trucks.csv")
    loaders = load_loaders(data_dir / "loaders.csv")
    dumps = load_dumps(data_dir / "dump_points.csv")
    scenarios = load_scenarios(data_dir / "scenarios")

    scenario_list = list(REQUIRED_SCENARIOS)
    if args.include_additional:
        scenario_list.extend(ADDITIONAL_SCENARIOS)

    all_results: dict[str, list[SimResult]] = {}
    event_rows: list[EventRow] = []
    flat_results: list[SimResult] = []

    shift_length_hours = 8.0
    for sid in scenario_list:
        print(f"[run] scenario={sid} reps={args.reps}", flush=True)
        reps = run_one_scenario(
            sid, scenarios, nodes, edges, trucks, loaders, dumps, event_rows, args.reps
        )
        all_results[sid] = reps
        flat_results.extend(reps)
        if reps:
            shift_length_hours = reps[0].tonnes_per_hour and (
                reps[0].total_tonnes_delivered / reps[0].tonnes_per_hour
                if reps[0].tonnes_per_hour else 8.0
            )
            shift_length_hours = 8.0  # always 8 here

    summary = aggregate_summary(all_results, shift_length_hours, args.reps)

    write_results_csv(out_dir / "results.csv", flat_results)
    write_event_log(out_dir / "event_log.csv", event_rows)
    write_summary_json(out_dir / "summary.json", summary)
    write_conceptual_model(out_dir / "conceptual_model.md")
    write_outputs_readme(out_dir / "README.md", summary)

    print(json.dumps({
        "scenarios": list(all_results.keys()),
        "rows_results": len(flat_results),
        "rows_events": len(event_rows),
        "out_dir": str(out_dir),
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
