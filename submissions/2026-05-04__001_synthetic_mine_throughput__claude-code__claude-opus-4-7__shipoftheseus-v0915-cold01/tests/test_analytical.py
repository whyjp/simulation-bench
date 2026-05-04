"""Analytical-bound cross-check: simulated baseline vs theoretical crusher cap."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from mine_sim.experiment import run_replication
from mine_sim.scenario import load_scenarios

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# Crusher mean dump time = 3.5 min so 60/3.5 ~= 17.14 trucks/h * 100 t = 1714 t/h.
CRUSHER_BOUND_TPH = 60.0 / 3.5 * 100.0


def test_baseline_within_85_to_100_pct_of_crusher_bound() -> None:
    cfg = load_scenarios(DATA / "scenarios", ["baseline"])["baseline"]
    nodes = pd.read_csv(DATA / "nodes.csv", dtype={"node_id": str})
    edges = pd.read_csv(DATA / "edges.csv",
                        dtype={"edge_id": str, "from_node": str, "to_node": str})
    trucks = pd.read_csv(DATA / "trucks.csv", dtype={"truck_id": str})
    loaders = pd.read_csv(DATA / "loaders.csv",
                          dtype={"loader_id": str, "node_id": str})
    dumps = pd.read_csv(DATA / "dump_points.csv",
                        dtype={"dump_id": str, "node_id": str})

    rows = []
    for r in range(5):
        row, _, _, _ = run_replication(cfg, nodes, edges, trucks, loaders, dumps,
                                        12345, 0, r)
        rows.append(row["tonnes_per_hour"])
    mean_tph = sum(rows) / len(rows)

    ratio = mean_tph / CRUSHER_BOUND_TPH
    assert 0.85 <= ratio <= 1.0, \
        f"baseline mean t/h {mean_tph:.1f} ratio {ratio:.3f} outside [0.85, 1.00]"
