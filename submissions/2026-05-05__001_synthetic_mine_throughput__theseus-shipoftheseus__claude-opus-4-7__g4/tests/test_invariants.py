"""Invariant tests for the mine throughput simulation.

Covers:
  - I1 mass conservation (3-truck quick rep)
  - I3 monotonic event_log time
  - I5 ramp_closed produces a non-empty bypass path (no RouteNotFound)
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = ROOT.parent.parent
DATA_DIR = REPO_ROOT / "benchmarks" / "001_synthetic_mine_throughput" / "data"

sys.path.insert(0, str(ROOT))

from mine_sim.data_io import load_inputs, load_scenarios
from mine_sim.simulation import run_replication
from mine_sim.invariants import check_all
from mine_sim.graph import build_graph, shortest_time_path, RouteNotFound


class InvariantTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = load_inputs(DATA_DIR)
        cls.scenarios = load_scenarios(DATA_DIR)

    def test_i1_mass_conservation_baseline(self):
        scen = self.scenarios["baseline"]
        r = run_replication(self.inputs, scen, rep_idx=0)
        check_all(r, scen)
        cycles_tonnes = sum(c.payload_tonnes for c in r.cycles)
        self.assertAlmostEqual(r.total_tonnes_delivered, cycles_tonnes, places=6)
        # And tonnes should be > 0 (something happened in 8h)
        self.assertGreater(r.total_tonnes_delivered, 0.0)

    def test_i3_monotonic_event_log(self):
        scen = self.scenarios["baseline"]
        r = run_replication(self.inputs, scen, rep_idx=0)
        last = -1.0
        for ev in r.events:
            self.assertGreaterEqual(ev.time_min, last - 1e-9)
            last = ev.time_min

    def test_i5_ramp_closed_has_bypass(self):
        scen = self.scenarios["ramp_closed"]
        g, _edges = build_graph(self.inputs, scen)
        path_to_north = shortest_time_path(g, "PARK", "LOAD_N", loaded=False)
        path_to_south = shortest_time_path(g, "PARK", "LOAD_S", loaded=False)
        self.assertGreater(len(path_to_north), 0)
        self.assertGreater(len(path_to_south), 0)
        # Path to LOAD_N must not include closed E03_UP
        self.assertNotIn("E03_UP", path_to_north)
        self.assertNotIn("E03_UP", path_to_south)

    def test_truck_count_subset(self):
        scen = self.scenarios["trucks_4"]
        self.assertEqual(scen.truck_count, 4)
        r = run_replication(self.inputs, scen, rep_idx=0)
        # Only the first 4 truck_ids should appear in cycles.
        seen = {c.truck_id for c in r.cycles}
        self.assertTrue(seen.issubset({"T01", "T02", "T03", "T04"}))


if __name__ == "__main__":
    unittest.main()
