"""Mine topology graph and shortest-time path computation.

Edge weights:
  time_empty_min  = (distance_m / 1000) / max_speed_kph * 60
  time_loaded_min = time_empty_min / loaded_speed_factor (loaded is slower)

Travel-time noise (lognormal cv) is applied per traversal in `truck.py`,
NOT baked into edge weights here, so routing is deterministic per scenario.
"""

from __future__ import annotations

from typing import Iterable

import networkx as nx

from .data_io import Edge, Inputs, Scenario


def _edge_time_min(distance_m: float, max_speed_kph: float) -> float:
    return (distance_m / 1000.0) / max_speed_kph * 60.0


def _apply_edge_overrides(edges: list[Edge], overrides: dict) -> list[Edge]:
    out: list[Edge] = []
    for e in edges:
        ov = overrides.get(e.edge_id, {})
        if not ov:
            out.append(e)
            continue
        new_e = Edge(
            edge_id=e.edge_id,
            from_node=e.from_node,
            to_node=e.to_node,
            distance_m=ov.get("distance_m", e.distance_m),
            max_speed_kph=ov.get("max_speed_kph", e.max_speed_kph),
            road_type=ov.get("road_type", e.road_type),
            capacity=int(ov.get("capacity", e.capacity)),
            closed=bool(ov.get("closed", e.closed)),
            metadata=e.metadata,
        )
        out.append(new_e)
    return out


def build_graph(
    inputs: Inputs,
    scenario: Scenario,
    loaded_speed_factor: float = 0.85,
) -> tuple[nx.DiGraph, list[Edge]]:
    """Return a directed graph + the (possibly overridden) edge list.

    Closed edges are still added but excluded from path queries via a
    runtime weight selector (`shortest_time_path` filters them).
    """
    edges = _apply_edge_overrides(inputs.edges, scenario.edge_overrides)
    g = nx.DiGraph()
    for nid, n in inputs.nodes.items():
        g.add_node(nid, node_type=n.node_type)
    for e in edges:
        t_empty = _edge_time_min(e.distance_m, e.max_speed_kph)
        t_loaded = t_empty / loaded_speed_factor
        g.add_edge(
            e.from_node,
            e.to_node,
            edge_id=e.edge_id,
            distance_m=e.distance_m,
            max_speed_kph=e.max_speed_kph,
            capacity=e.capacity,
            closed=e.closed,
            time_empty_min=t_empty,
            time_loaded_min=t_loaded,
        )
    return g, edges


class RouteNotFound(Exception):
    """Raised when no path exists between two nodes (e.g. fully closed ramp)."""


def shortest_time_path(g: nx.DiGraph, src: str, dst: str, loaded: bool) -> list[str]:
    """Return list of edge_ids along the shortest-time path. Closed edges excluded.

    Raises RouteNotFound on isolation. (Invariant I5.)
    """
    weight_key = "time_loaded_min" if loaded else "time_empty_min"

    def w(u, v, d):
        if d.get("closed", False):
            return None  # networkx ignores edges where weight returns None
        return d[weight_key]

    try:
        node_path = nx.shortest_path(g, src, dst, weight=w)
    except (nx.NetworkXNoPath, nx.NodeNotFound) as exc:
        raise RouteNotFound(f"No path from {src} to {dst} (loaded={loaded})") from exc

    edge_ids: list[str] = []
    for u, v in zip(node_path[:-1], node_path[1:]):
        edge_ids.append(g[u][v]["edge_id"])
    return edge_ids


def precompute_paths(
    g: nx.DiGraph, loader_node_ids: Iterable[str], park_id: str, crusher_id: str
) -> dict[tuple[str, str, bool], list[str]]:
    """Precompute the canonical paths used by every truck cycle."""
    paths: dict[tuple[str, str, bool], list[str]] = {}
    for lid in loader_node_ids:
        paths[(park_id, lid, False)] = shortest_time_path(g, park_id, lid, loaded=False)
        paths[(lid, crusher_id, True)] = shortest_time_path(g, lid, crusher_id, loaded=True)
        paths[(crusher_id, lid, False)] = shortest_time_path(g, crusher_id, lid, loaded=False)
    return paths
