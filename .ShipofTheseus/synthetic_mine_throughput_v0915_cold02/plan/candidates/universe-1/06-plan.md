---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.16
phase: "06-plan"
project: synthetic_mine_throughput_v0915_cold02
fingerprint: sha256-u1-plan-v0915-cold02
prev_fingerprint: sha256-u1-meta-v0915-cold02
created_at: 2026-05-04T00:00:14Z
universe: universe-1
---

# Universe-1 plan — Domain-first (winner)

## Architecture

The SimPy environment owns the simulation clock. Each truck is a SimPy
process implemented as a generator that:
1. requests a loader (chosen by dispatcher service);
2. yields travel-edge resource requests in sequence (router service);
3. requests the crusher;
4. emits events into a per-replication event sink.

Routing, dispatching and metrics are stateless modules called by the
truck-process generator. There is no central event-loop in user code —
SimPy's `env.run(until=shift_minutes)` is the loop.

## Modules (mapping → 06-plan.md TODO IDs)

- `mine_sim/topology.py` (T-002): networkx DiGraph + node/edge metadata.
- `mine_sim/scenario.py` (T-003): scenario YAML deep-merge.
- `mine_sim/routing.py` (T-004): `Router.shortest_path(src, dst)` on open
  subgraph; cached per-scenario.
- `mine_sim/model.py` (T-005): `MineModel` builds `simpy.Resource` per
  loader, crusher, and capacity-constrained edge; `truck_process(env,
  truck_id)` is the generator.
- `mine_sim/experiment.py` (T-006): replication driver — for each rep,
  build fresh env, fresh resources, run until `shift_minutes`, return
  `ReplicationResult`.
- `mine_sim/metrics.py` (T-007): aggregate per-rep results into mean +
  t-CI95.
- `mine_sim/io_outputs.py` (T-008): CSV / JSON writers.

## Test plan (TDD-style 5 sub-phase implementation)

1. **Sub-08-1 Red**: `test_topology_loads_14_nodes_34_edges` fails.
2. **Sub-08-2 Green**: implement `Topology.from_data_dir`, test passes.
3. **Sub-08-3 Red**: `test_router_avoids_closed_ramp` fails.
4. **Sub-08-4 Green**: implement `Router` with open-subgraph shortest path.
5. **Sub-08-5 Refactor**: extract pure `_path_cost(graph, path)` helper.

After modules pass tests, integrate via `run_experiment.py` and run all 6 scenarios.
