"""Topology loader: CSV files -> directed graph + entity dictionaries."""
from __future__ import annotations

import copy
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import networkx as nx
import pandas as pd


@dataclass
class NodeMeta:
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
class EdgeMeta:
    edge_id: str
    from_node: str
    to_node: str
    distance_m: float
    max_speed_kph: float
    road_type: str
    capacity: float
    closed: bool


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


@dataclass
class TruckMeta:
    truck_id: str
    payload_tonnes: float
    empty_speed_factor: float
    loaded_speed_factor: float
    availability: float
    start_node: str


@dataclass
class Topology:
    graph: nx.DiGraph
    nodes: dict[str, NodeMeta]
    edges: dict[str, EdgeMeta]
    loaders: dict[str, LoaderMeta]
    dump_points: dict[str, DumpMeta]
    trucks: list[TruckMeta]

    def cap1_edge_ids(self) -> set[str]:
        return {e.edge_id for e in self.edges.values() if e.capacity is not None and e.capacity <= 1 and not e.closed}

    def active_graph(self) -> nx.DiGraph:
        g = nx.DiGraph()
        for n, meta in self.nodes.items():
            g.add_node(n, **meta.__dict__)
        for e in self.edges.values():
            if e.closed:
                continue
            travel_min = (e.distance_m / max(e.max_speed_kph, 1e-6)) * (60.0 / 1000.0)
            g.add_edge(
                e.from_node,
                e.to_node,
                edge_id=e.edge_id,
                distance_m=e.distance_m,
                max_speed_kph=e.max_speed_kph,
                road_type=e.road_type,
                capacity=e.capacity,
                travel_min=travel_min,
            )
        return g

    def deepcopy(self) -> "Topology":
        return copy.deepcopy(self)


def _to_bool(x: Any) -> bool:
    if isinstance(x, bool):
        return x
    if isinstance(x, str):
        return x.strip().lower() in {"true", "1", "yes", "y"}
    return bool(x)


def _maybe_float(x: Any) -> float | None:
    if x is None or pd.isna(x):
        return None
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def load_topology(data_dir: Path) -> Topology:
    data_dir = Path(data_dir)

    nodes_df = pd.read_csv(data_dir / "nodes.csv")
    edges_df = pd.read_csv(data_dir / "edges.csv")
    loaders_df = pd.read_csv(data_dir / "loaders.csv")
    dumps_df = pd.read_csv(data_dir / "dump_points.csv")
    trucks_df = pd.read_csv(data_dir / "trucks.csv")

    nodes: dict[str, NodeMeta] = {}
    for _, r in nodes_df.iterrows():
        nodes[r["node_id"]] = NodeMeta(
            node_id=r["node_id"],
            node_name=str(r.get("node_name", "")),
            node_type=str(r["node_type"]),
            x_m=float(r["x_m"]),
            y_m=float(r["y_m"]),
            z_m=float(r["z_m"]),
            capacity=_maybe_float(r.get("capacity")),
            service_time_mean_min=_maybe_float(r.get("service_time_mean_min")),
            service_time_sd_min=_maybe_float(r.get("service_time_sd_min")),
        )

    edges: dict[str, EdgeMeta] = {}
    for _, r in edges_df.iterrows():
        cap = _maybe_float(r.get("capacity"))
        if cap is None:
            cap = 999.0
        edges[r["edge_id"]] = EdgeMeta(
            edge_id=r["edge_id"],
            from_node=r["from_node"],
            to_node=r["to_node"],
            distance_m=float(r["distance_m"]),
            max_speed_kph=float(r["max_speed_kph"]),
            road_type=str(r["road_type"]),
            capacity=cap,
            closed=_to_bool(r.get("closed", False)),
        )

    loaders: dict[str, LoaderMeta] = {}
    for _, r in loaders_df.iterrows():
        loaders[r["loader_id"]] = LoaderMeta(
            loader_id=r["loader_id"],
            node_id=r["node_id"],
            capacity=int(r["capacity"]),
            bucket_capacity_tonnes=float(r["bucket_capacity_tonnes"]),
            mean_load_time_min=float(r["mean_load_time_min"]),
            sd_load_time_min=float(r["sd_load_time_min"]),
            availability=float(r["availability"]),
        )

    dump_points: dict[str, DumpMeta] = {}
    for _, r in dumps_df.iterrows():
        dump_points[r["dump_id"]] = DumpMeta(
            dump_id=r["dump_id"],
            node_id=r["node_id"],
            type=str(r["type"]),
            capacity=int(r["capacity"]),
            mean_dump_time_min=float(r["mean_dump_time_min"]),
            sd_dump_time_min=float(r["sd_dump_time_min"]),
        )

    trucks: list[TruckMeta] = []
    for _, r in trucks_df.iterrows():
        trucks.append(
            TruckMeta(
                truck_id=r["truck_id"],
                payload_tonnes=float(r["payload_tonnes"]),
                empty_speed_factor=float(r["empty_speed_factor"]),
                loaded_speed_factor=float(r["loaded_speed_factor"]),
                availability=float(r["availability"]),
                start_node=str(r["start_node"]),
            )
        )

    topo = Topology(
        graph=nx.DiGraph(),
        nodes=nodes,
        edges=edges,
        loaders=loaders,
        dump_points=dump_points,
        trucks=trucks,
    )
    topo.graph = topo.active_graph()
    return topo
