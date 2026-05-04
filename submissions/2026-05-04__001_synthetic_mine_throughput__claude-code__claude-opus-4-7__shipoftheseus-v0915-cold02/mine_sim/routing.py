"""Routing on the open subgraph (after applying scenario edge_overrides)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import networkx as nx

from .topology import Topology
from .scenario import Scenario


@dataclass
class RoutePlan:
    nodes: list[str]
    edges: list[str]
    total_time_min: float


class Router:
    def __init__(self, topology: Topology, scenario: Scenario) -> None:
        self.topology = topology
        self.scenario = scenario
        self.graph = self._apply_overrides(topology.graph, scenario)
        self._cache: dict[tuple[str, str], Optional[RoutePlan]] = {}

    @staticmethod
    def _apply_overrides(graph: nx.DiGraph, scenario: Scenario) -> nx.DiGraph:
        g = graph.copy()
        for eid, overrides in scenario.edge_overrides.items():
            for u, v, data in g.edges(data=True):
                if data.get("edge_id") == eid:
                    if "closed" in overrides:
                        data["closed"] = bool(overrides["closed"])
                    if "max_speed_kph" in overrides:
                        new_speed = float(overrides["max_speed_kph"])
                        data["max_speed_kph"] = new_speed
                        if new_speed > 0:
                            data["travel_min"] = data["distance_m"] / (new_speed * 1000.0 / 60.0)
                    if "capacity" in overrides:
                        data["capacity"] = int(overrides["capacity"])
                    break
        # Remove closed edges from the graph used for routing.
        closed_edges = [(u, v) for u, v, d in g.edges(data=True) if d.get("closed")]
        for u, v in closed_edges:
            g.remove_edge(u, v)
        return g

    def shortest_path(self, src: str, dst: str) -> Optional[RoutePlan]:
        key = (src, dst)
        if key in self._cache:
            return self._cache[key]
        try:
            nodes = nx.shortest_path(self.graph, src, dst, weight="travel_min")
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            self._cache[key] = None
            return None
        edges, total = [], 0.0
        for a, b in zip(nodes[:-1], nodes[1:]):
            d = self.graph[a][b]
            edges.append(d["edge_id"])
            total += d["travel_min"]
        plan = RoutePlan(nodes=nodes, edges=edges, total_time_min=total)
        self._cache[key] = plan
        return plan

    def edge_capacity(self, edge_id: str) -> int:
        for _, _, d in self.graph.edges(data=True):
            if d.get("edge_id") == edge_id:
                return int(d.get("capacity", 999))
        return 999

    def edge_travel_min(self, edge_id: str) -> float:
        for _, _, d in self.graph.edges(data=True):
            if d.get("edge_id") == edge_id:
                return float(d.get("travel_min", 0.0))
        return 0.0
