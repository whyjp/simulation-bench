"""Shortest-time routing on the active subgraph."""
from __future__ import annotations

from functools import lru_cache
from typing import Iterable

import networkx as nx


def edge_travel_min(graph: nx.DiGraph, u: str, v: str) -> float:
    return float(graph[u][v]["travel_min"])


def shortest_time_path(graph: nx.DiGraph, src: str, dst: str) -> tuple[list[str], float]:
    """Return (node_path, expected_total_minutes)."""
    if src == dst:
        return [src], 0.0
    path = nx.dijkstra_path(graph, src, dst, weight="travel_min")
    total = sum(graph[path[i]][path[i + 1]]["travel_min"] for i in range(len(path) - 1))
    return path, float(total)


def precompute_paths(graph: nx.DiGraph, sources: Iterable[str], destinations: Iterable[str]) -> dict[tuple[str, str], tuple[list[str], float]]:
    out: dict[tuple[str, str], tuple[list[str], float]] = {}
    for s in sources:
        for d in destinations:
            try:
                out[(s, d)] = shortest_time_path(graph, s, d)
            except nx.NetworkXNoPath:
                out[(s, d)] = ([], float("inf"))
    return out


def edges_along(path: list[str], graph: nx.DiGraph) -> list[tuple[str, str, str]]:
    """Return list of (u, v, edge_id) along a node path."""
    out: list[tuple[str, str, str]] = []
    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        eid = graph[u][v]["edge_id"]
        out.append((u, v, eid))
    return out
