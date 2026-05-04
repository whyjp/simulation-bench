---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.16
phase: "05-decisions"
project: synthetic_mine_throughput_v0915_cold02
fingerprint: sha256-decisions-v0915-cold02
prev_fingerprint: sha256-runtime-prereq-v0915-cold02
created_at: 2026-05-04T00:00:10Z
---

# Phase 05 — Decisions (critique-resolved)

## D1 — Capacity-constrained edges

**Decision:** Treat edges with `capacity` < 999 as SimPy `Resource` with that
integer capacity. Trucks `request()` the resource for the duration of their
travel along that edge.

**Why:** matches the prompt ("Some road segments are capacity-constrained
and should be treated as shared resources"). The ramp `E03_UP/DOWN` is
capacity 1 — single-truck — which is the intended bottleneck.

**Alternative considered:** Token-bucket model. Rejected — adds complexity
without changing first-order results.

## D2 — Routing recomputation cadence

**Decision:** Compute the open subgraph once per scenario (after applying
`edge_overrides.closed=true`), and pre-compute shortest paths between
all `(loader, crusher, park)` pairs. Reuse for all replications.

**Why:** Topology does not change within a replication; recomputing per
truck-cycle would be wasteful.

## D3 — Dispatch policy concrete form

**Decision:** When a truck departs PARK or finishes dumping at CRUSH, it
chooses the loader with `(loader_queue_length, expected_arrival_time +
expected_load_time + travel_to_crusher)` minimised. Ties → lower mean
loading time → loader_id alphabetical.

**Why:** "nearest available loader" + "shortest expected cycle time" tie
breaker (per scenario YAML).

## D4 — Crusher utilisation measurement

**Decision:** Wrap `crusher` resource access with start/end timestamps.
`crusher_utilisation = sum(busy_intervals) / shift_length_minutes`.

## D5 — Top bottlenecks

**Decision:** Rank by mean queue-wait time across reps:
1. crusher queue
2. loader queue (per loader)
3. constrained edge wait (E03_UP, E03_DOWN, pit roads, dump_approach)

Report top-3 in `summary.json.scenarios.<sid>.top_bottlenecks`.

## D6 — Drift contingency

If `nx.shortest_path` raises `NetworkXNoPath` for `LOAD_S → CRUSH` under
`ramp_closed`: log a `route_blocked` event, mark replication "degraded",
and continue. Tonnes from that truck for that replication = 0 from that point.
Do NOT crash.
