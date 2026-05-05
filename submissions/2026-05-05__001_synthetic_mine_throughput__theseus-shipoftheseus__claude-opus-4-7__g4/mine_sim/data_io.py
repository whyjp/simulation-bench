"""Loaders for nodes/edges/trucks/loaders/dump_points + scenario YAMLs.

Handles scenario inheritance ('inherits: baseline') by deep-merging delta keys.
"""

from __future__ import annotations

import csv
import copy
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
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
    metadata: str


@dataclass
class Edge:
    edge_id: str
    from_node: str
    to_node: str
    distance_m: float
    max_speed_kph: float
    road_type: str
    capacity: int
    closed: bool
    metadata: str


@dataclass
class Truck:
    truck_id: str
    payload_tonnes: float
    empty_speed_factor: float
    loaded_speed_factor: float
    availability: float
    start_node: str


@dataclass
class Loader:
    loader_id: str
    node_id: str
    capacity: int
    bucket_capacity_tonnes: float
    mean_load_time_min: float
    sd_load_time_min: float
    availability: float


@dataclass
class Dump:
    dump_id: str
    node_id: str
    type: str
    capacity: int
    mean_dump_time_min: float
    sd_dump_time_min: float


@dataclass
class Inputs:
    nodes: dict[str, Node]
    edges: list[Edge]
    trucks: list[Truck]
    loaders: dict[str, Loader]
    dumps: dict[str, Dump]


@dataclass
class Scenario:
    scenario_id: str
    description: str
    shift_length_hours: int
    replications: int
    base_random_seed: int
    warmup_minutes: float
    truck_count: int
    edge_overrides: dict[str, dict[str, Any]] = field(default_factory=dict)
    node_overrides: dict[str, dict[str, Any]] = field(default_factory=dict)
    dump_point_overrides: dict[str, dict[str, Any]] = field(default_factory=dict)
    routing: dict[str, Any] = field(default_factory=dict)
    dispatching: dict[str, Any] = field(default_factory=dict)
    stochasticity: dict[str, Any] = field(default_factory=dict)
    raw: dict[str, Any] = field(default_factory=dict)

    @property
    def shift_min(self) -> float:
        return self.shift_length_hours * 60.0

    @property
    def travel_time_noise_cv(self) -> float:
        return float(self.stochasticity.get("travel_time_noise_cv", 0.0))


def _none_or_float(v: str) -> float | None:
    return float(v) if v not in ("", None) else None


def _none_or_int(v: str) -> int | None:
    return int(v) if v not in ("", None) else None


def _bool(v: str) -> bool:
    return str(v).strip().lower() in ("1", "true", "t", "yes", "y")


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def load_inputs(data_dir: Path) -> Inputs:
    """Load all input CSVs from `data_dir`."""
    nodes = {}
    for row in _read_csv(data_dir / "nodes.csv"):
        nodes[row["node_id"]] = Node(
            node_id=row["node_id"],
            node_name=row["node_name"],
            node_type=row["node_type"],
            x_m=float(row["x_m"]),
            y_m=float(row["y_m"]),
            z_m=float(row["z_m"]),
            capacity=_none_or_float(row.get("capacity", "")),
            service_time_mean_min=_none_or_float(row.get("service_time_mean_min", "")),
            service_time_sd_min=_none_or_float(row.get("service_time_sd_min", "")),
            metadata=row.get("metadata", ""),
        )

    edges: list[Edge] = []
    for row in _read_csv(data_dir / "edges.csv"):
        edges.append(Edge(
            edge_id=row["edge_id"],
            from_node=row["from_node"],
            to_node=row["to_node"],
            distance_m=float(row["distance_m"]),
            max_speed_kph=float(row["max_speed_kph"]),
            road_type=row["road_type"],
            capacity=int(row["capacity"]),
            closed=_bool(row.get("closed", "false")),
            metadata=row.get("metadata", ""),
        ))

    trucks = []
    for row in _read_csv(data_dir / "trucks.csv"):
        trucks.append(Truck(
            truck_id=row["truck_id"],
            payload_tonnes=float(row["payload_tonnes"]),
            empty_speed_factor=float(row["empty_speed_factor"]),
            loaded_speed_factor=float(row["loaded_speed_factor"]),
            availability=float(row["availability"]),
            start_node=row["start_node"],
        ))

    loaders = {}
    for row in _read_csv(data_dir / "loaders.csv"):
        loaders[row["loader_id"]] = Loader(
            loader_id=row["loader_id"],
            node_id=row["node_id"],
            capacity=int(row["capacity"]),
            bucket_capacity_tonnes=float(row["bucket_capacity_tonnes"]),
            mean_load_time_min=float(row["mean_load_time_min"]),
            sd_load_time_min=float(row["sd_load_time_min"]),
            availability=float(row["availability"]),
        )

    dumps = {}
    for row in _read_csv(data_dir / "dump_points.csv"):
        dumps[row["dump_id"]] = Dump(
            dump_id=row["dump_id"],
            node_id=row["node_id"],
            type=row["type"],
            capacity=int(row["capacity"]),
            mean_dump_time_min=float(row["mean_dump_time_min"]),
            sd_dump_time_min=float(row["sd_dump_time_min"]),
        )

    return Inputs(nodes=nodes, edges=edges, trucks=trucks, loaders=loaders, dumps=dumps)


def _deep_merge(base: dict[str, Any], delta: dict[str, Any]) -> dict[str, Any]:
    """Right-biased deep merge of nested dicts."""
    out = copy.deepcopy(base)
    for k, v in delta.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def _scenario_from_dict(raw: dict[str, Any]) -> Scenario:
    sim = raw.get("simulation", {})
    return Scenario(
        scenario_id=raw["scenario_id"],
        description=raw.get("description", ""),
        shift_length_hours=int(sim.get("shift_length_hours", 8)),
        replications=int(sim.get("replications", 30)),
        base_random_seed=int(sim.get("base_random_seed", 12345)),
        warmup_minutes=float(sim.get("warmup_minutes", 0)),
        truck_count=int(raw.get("fleet", {}).get("truck_count", 8)),
        edge_overrides=raw.get("edge_overrides", {}) or {},
        node_overrides=raw.get("node_overrides", {}) or {},
        dump_point_overrides=raw.get("dump_point_overrides", {}) or {},
        routing=raw.get("routing", {}),
        dispatching=raw.get("dispatching", {}),
        stochasticity=raw.get("stochasticity", {}),
        raw=raw,
    )


def load_scenarios(data_dir: Path) -> dict[str, Scenario]:
    """Load all scenario YAMLs and resolve `inherits:` chains."""
    scen_dir = data_dir / "scenarios"
    raw_by_id: dict[str, dict[str, Any]] = {}
    for path in sorted(scen_dir.glob("*.yaml")):
        with path.open(encoding="utf-8") as f:
            doc = yaml.safe_load(f)
        raw_by_id[doc["scenario_id"]] = doc

    resolved: dict[str, dict[str, Any]] = {}

    def resolve(sid: str) -> dict[str, Any]:
        if sid in resolved:
            return resolved[sid]
        doc = raw_by_id[sid]
        if "inherits" in doc:
            parent = resolve(doc["inherits"])
            merged = _deep_merge(parent, {k: v for k, v in doc.items() if k != "inherits"})
            merged["scenario_id"] = sid
        else:
            merged = doc
        resolved[sid] = merged
        return merged

    return {sid: _scenario_from_dict(resolve(sid)) for sid in raw_by_id}
