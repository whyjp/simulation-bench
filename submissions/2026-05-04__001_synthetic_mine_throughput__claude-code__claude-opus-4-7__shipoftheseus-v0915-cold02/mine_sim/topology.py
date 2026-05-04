"""Topology loader: nodes / edges / trucks / loaders / dump_points → networkx graph."""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import networkx as nx


@dataclass
class NodeMeta:
    node_id: str
    node_name: str
    node_type: str
    x_m: float
    y_m: float
    z_m: float
    capacity: Optional[int] = None
    service_time_mean_min: Optional[float] = None
    service_time_sd_min: Optional[float] = None
    metadata: str = ""


@dataclass
class EdgeMeta:
    edge_id: str
    from_node: str
    to_node: str
    distance_m: float
    max_speed_kph: float
    road_type: str
    capacity: int
    closed: bool = False
    metadata: str = ""

    @property
    def base_travel_min(self) -> float:
        if self.max_speed_kph <= 0:
            return float("inf")
        speed_mpm = self.max_speed_kph * 1000.0 / 60.0
        return self.distance_m / speed_mpm


@dataclass
class TruckMeta:
    truck_id: str
    payload_tonnes: float
    empty_speed_factor: float
    loaded_speed_factor: float
    availability: float
    start_node: str


@dataclass
class LoaderMeta:
    loader_id: str
    node_id: str
    capacity: int
    bucket_capacity_tonnes: float
    mean_load_time_min: float
    sd_load_time_min: float
    availability: float


@dataclass
class DumpMeta:
    dump_id: str
    node_id: str
    type: str
    capacity: int
    mean_dump_time_min: float
    sd_dump_time_min: float


def _to_float(s: str, default: float = 0.0) -> float:
    s = (s or "").strip()
    if not s:
        return default
    try:
        return float(s)
    except ValueError:
        return default


def _to_int(s: str, default: int = 0) -> int:
    s = (s or "").strip()
    if not s:
        return default
    try:
        return int(float(s))
    except ValueError:
        return default


def _to_bool(s: str) -> bool:
    return (s or "").strip().lower() in {"true", "1", "yes", "y"}


@dataclass
class Topology:
    graph: nx.DiGraph
    nodes: dict[str, NodeMeta] = field(default_factory=dict)
    edges: dict[str, EdgeMeta] = field(default_factory=dict)
    trucks: list[TruckMeta] = field(default_factory=list)
    loaders: list[LoaderMeta] = field(default_factory=list)
    dump_points: list[DumpMeta] = field(default_factory=list)

    @classmethod
    def from_data_dir(cls, data_dir: Path) -> "Topology":
        data_dir = Path(data_dir)
        nodes = _read_nodes(data_dir / "nodes.csv")
        edges = _read_edges(data_dir / "edges.csv")
        trucks = _read_trucks(data_dir / "trucks.csv")
        loaders = _read_loaders(data_dir / "loaders.csv")
        dumps = _read_dump_points(data_dir / "dump_points.csv")

        g = nx.DiGraph()
        for nid, meta in nodes.items():
            g.add_node(nid, **{
                "node_type": meta.node_type,
                "x_m": meta.x_m, "y_m": meta.y_m, "z_m": meta.z_m,
            })
        for em in edges.values():
            g.add_edge(em.from_node, em.to_node, edge_id=em.edge_id,
                       distance_m=em.distance_m,
                       max_speed_kph=em.max_speed_kph,
                       capacity=em.capacity,
                       road_type=em.road_type,
                       closed=em.closed,
                       travel_min=em.base_travel_min)
        return cls(graph=g, nodes=nodes, edges=edges, trucks=trucks,
                   loaders=loaders, dump_points=dumps)


def _read_nodes(path: Path) -> dict[str, NodeMeta]:
    out = {}
    with path.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            nid = row["node_id"].strip()
            if not nid:
                continue
            out[nid] = NodeMeta(
                node_id=nid,
                node_name=row.get("node_name", "").strip(),
                node_type=row.get("node_type", "").strip(),
                x_m=_to_float(row.get("x_m", "0")),
                y_m=_to_float(row.get("y_m", "0")),
                z_m=_to_float(row.get("z_m", "0")),
                capacity=_to_int(row.get("capacity", "")) or None,
                service_time_mean_min=_to_float(row.get("service_time_mean_min", "")) or None,
                service_time_sd_min=_to_float(row.get("service_time_sd_min", "")) or None,
                metadata=row.get("metadata", ""),
            )
    return out


def _read_edges(path: Path) -> dict[str, EdgeMeta]:
    out = {}
    with path.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            eid = row["edge_id"].strip()
            if not eid:
                continue
            out[eid] = EdgeMeta(
                edge_id=eid,
                from_node=row["from_node"].strip(),
                to_node=row["to_node"].strip(),
                distance_m=_to_float(row.get("distance_m", "0")),
                max_speed_kph=_to_float(row.get("max_speed_kph", "0")),
                road_type=row.get("road_type", "").strip(),
                capacity=_to_int(row.get("capacity", "999"), 999),
                closed=_to_bool(row.get("closed", "false")),
                metadata=row.get("metadata", ""),
            )
    return out


def _read_trucks(path: Path) -> list[TruckMeta]:
    out: list[TruckMeta] = []
    with path.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            tid = row["truck_id"].strip()
            if not tid:
                continue
            out.append(TruckMeta(
                truck_id=tid,
                payload_tonnes=_to_float(row.get("payload_tonnes", "100")),
                empty_speed_factor=_to_float(row.get("empty_speed_factor", "1.0"), 1.0),
                loaded_speed_factor=_to_float(row.get("loaded_speed_factor", "0.85"), 0.85),
                availability=_to_float(row.get("availability", "1.0"), 1.0),
                start_node=row.get("start_node", "PARK").strip(),
            ))
    return out


def _read_loaders(path: Path) -> list[LoaderMeta]:
    out: list[LoaderMeta] = []
    with path.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            lid = row["loader_id"].strip()
            if not lid:
                continue
            out.append(LoaderMeta(
                loader_id=lid,
                node_id=row["node_id"].strip(),
                capacity=_to_int(row.get("capacity", "1"), 1),
                bucket_capacity_tonnes=_to_float(row.get("bucket_capacity_tonnes", "100")),
                mean_load_time_min=_to_float(row.get("mean_load_time_min", "5")),
                sd_load_time_min=_to_float(row.get("sd_load_time_min", "1")),
                availability=_to_float(row.get("availability", "1.0"), 1.0),
            ))
    return out


def _read_dump_points(path: Path) -> list[DumpMeta]:
    out: list[DumpMeta] = []
    with path.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            did = row["dump_id"].strip()
            if not did:
                continue
            out.append(DumpMeta(
                dump_id=did,
                node_id=row["node_id"].strip(),
                type=row.get("type", "").strip(),
                capacity=_to_int(row.get("capacity", "1"), 1),
                mean_dump_time_min=_to_float(row.get("mean_dump_time_min", "4")),
                sd_dump_time_min=_to_float(row.get("sd_dump_time_min", "1")),
            ))
    return out
