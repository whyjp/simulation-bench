"""Conservation / invariant tests on a single replication."""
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


def test_tonnes_only_on_dump_end(baseline_cfg: dict, frames) -> None:
    nodes, edges, trucks, loaders, dumps = frames
    row, ev_rows, _, _ = run_replication(baseline_cfg, nodes, edges, trucks, loaders,
                                          dumps, 12345, 0, 0)

    # Sum payload across all dump_end events
    dump_payload = sum(r[9] for r in ev_rows if r[4] == "dump_end")
    assert abs(dump_payload - row["total_tonnes_delivered"]) < 1e-6, \
        "Tonnes must equal sum of dump_end payloads"

    # No payload credited on any non-dump_end event for the row total
    other_payload_events = [r for r in ev_rows
                             if r[4] in ("load_start", "arrive_loader", "shift_start", "shift_end")
                             and r[9] != 0.0]
    assert other_payload_events == [], "Payload only on dump_end / load_end / arrive_crusher / edge_traversed"


def test_utilisations_in_unit_interval(baseline_cfg: dict, frames) -> None:
    nodes, edges, trucks, loaders, dumps = frames
    row, _, edge_util, _ = run_replication(baseline_cfg, nodes, edges, trucks, loaders,
                                            dumps, 12345, 0, 0)
    for k in ("crusher_utilisation", "loader_utilisation_L_N",
              "loader_utilisation_L_S", "average_truck_utilisation"):
        assert 0.0 <= row[k] <= 1.0, f"{k} = {row[k]} not in [0, 1]"
    for eid, u in edge_util.items():
        assert 0.0 <= u <= 1.0, f"edge {eid} utilisation {u} not in [0, 1]"


def test_throughput_under_crusher_bound(baseline_cfg: dict, frames) -> None:
    nodes, edges, trucks, loaders, dumps = frames
    row, _, _, _ = run_replication(baseline_cfg, nodes, edges, trucks, loaders,
                                    dumps, 12345, 0, 0)
    # Crusher mean dump time = 3.5 min => 60/3.5 ~= 17.14 trucks/h => 1714 t/h ceiling
    assert row["tonnes_per_hour"] <= 1714.5, \
        f"baseline t/h {row['tonnes_per_hour']} exceeds crusher analytical bound 1714"
