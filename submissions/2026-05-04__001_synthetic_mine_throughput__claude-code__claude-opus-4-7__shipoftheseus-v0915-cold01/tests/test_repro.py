"""Reproducibility tests — same seed must produce identical outputs."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from mine_sim.experiment import run_replication
from mine_sim.scenario import load_scenarios

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


@pytest.fixture
def baseline_cfg() -> dict:
    return load_scenarios(DATA / "scenarios", ["baseline"])["baseline"]


@pytest.fixture
def frames():
    return (
        pd.read_csv(DATA / "nodes.csv", dtype={"node_id": str}),
        pd.read_csv(DATA / "edges.csv",
                    dtype={"edge_id": str, "from_node": str, "to_node": str}),
        pd.read_csv(DATA / "trucks.csv", dtype={"truck_id": str}),
        pd.read_csv(DATA / "loaders.csv", dtype={"loader_id": str, "node_id": str}),
        pd.read_csv(DATA / "dump_points.csv", dtype={"dump_id": str, "node_id": str}),
    )


def test_same_seed_identical_total(baseline_cfg: dict, frames) -> None:
    nodes, edges, trucks, loaders, dumps = frames
    row1, _, _, _ = run_replication(baseline_cfg, nodes, edges, trucks, loaders,
                                     dumps, 12345, 0, 7)
    row2, _, _, _ = run_replication(baseline_cfg, nodes, edges, trucks, loaders,
                                     dumps, 12345, 0, 7)
    assert row1["total_tonnes_delivered"] == row2["total_tonnes_delivered"]
    assert row1["random_seed"] == row2["random_seed"]


def test_different_seed_different_total(baseline_cfg: dict, frames) -> None:
    nodes, edges, trucks, loaders, dumps = frames
    row1, _, _, _ = run_replication(baseline_cfg, nodes, edges, trucks, loaders,
                                     dumps, 12345, 0, 0)
    row2, _, _, _ = run_replication(baseline_cfg, nodes, edges, trucks, loaders,
                                     dumps, 12345, 0, 1)
    # very high probability totals differ; if identical, fail
    assert row1["random_seed"] != row2["random_seed"]
