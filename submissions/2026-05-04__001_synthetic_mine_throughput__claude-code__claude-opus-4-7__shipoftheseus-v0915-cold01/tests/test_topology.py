"""Topology tests — graph build, reachability, scenario overrides."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from mine_sim.topology import Topology

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


@pytest.fixture
def topo() -> Topology:
    nodes = pd.read_csv(DATA / "nodes.csv", dtype={"node_id": str})
    edges = pd.read_csv(DATA / "edges.csv",
                        dtype={"edge_id": str, "from_node": str, "to_node": str})
    return Topology(nodes, edges)


def test_baseline_graph_has_required_nodes(topo: Topology) -> None:
    g, _ = topo.graph_for_scenario(None)
    for n in ("PARK", "LOAD_N", "LOAD_S", "CRUSH"):
        assert n in g.nodes


def test_baseline_reachability(topo: Topology) -> None:
    g, _ = topo.graph_for_scenario(None)
    fails = topo.validate_reachability(g, ["PARK"], ["LOAD_N", "LOAD_S"], "CRUSH")
    assert fails == []


def test_ramp_closed_reroutes_via_bypass(topo: Topology) -> None:
    g, _ = topo.graph_for_scenario({
        "E03_UP": {"closed": True},
        "E03_DOWN": {"closed": True},
    })
    fails = topo.validate_reachability(g, ["PARK"], ["LOAD_N", "LOAD_S"], "CRUSH")
    assert fails == []
    path = topo.shortest_path(g, "PARK", "LOAD_N")
    assert path is not None
    assert "E03_UP" not in {g[u][v]["edge_id"] for u, v in zip(path[:-1], path[1:])}


def test_ramp_upgrade_speed_applied(topo: Topology) -> None:
    g, df = topo.graph_for_scenario({
        "E03_UP": {"capacity": 999, "max_speed_kph": 28},
    })
    e03 = df[df["edge_id"] == "E03_UP"].iloc[0]
    assert int(e03["capacity"]) == 999
    assert float(e03["max_speed_kph"]) == 28.0
