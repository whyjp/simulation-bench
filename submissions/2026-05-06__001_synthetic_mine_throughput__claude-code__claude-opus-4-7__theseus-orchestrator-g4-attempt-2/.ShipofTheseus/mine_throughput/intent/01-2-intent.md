---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "01-2-intent (refresh-1 sub-2: contracts + invariants)"
fingerprint: "intent-r1-2-g4-attempt2-v1"
prev_fingerprint: "intent-r1-1-g4-attempt2-v1"
created_at: "2026-05-06T00:06:15Z"
grade: G4
---

# Refresh-1.2 — Contracts and invariants (post-interview)

| Contract | Statement |
| --- | --- |
| C1 sim_horizon | sim_clock_min ∈ [0, 480]; events with t ≥ 480 are not counted toward throughput. |
| C2 reproducibility | rng = `np.random.default_rng(seed)`; seed = `base + 10000 * scenario_index + replication`. |
| C3 truck stochasticity | each truck's loading / dumping / travel-noise samples come from a *single* shared rng, drawn in deterministic event order. |
| C4 capacity-1 holdtime | A truck that requests an edge Resource holds it from `arrive_edge_start` until `arrive_edge_end` (= `entry + travel_time`). |
| C5 closed edges | After scenario overrides, an edge with `closed=true` is removed from the routing graph in BOTH directions referenced. |
| C6 fail loud | `nx.shortest_path(G_active, src, dst, weight='time')` raising `NetworkXNoPath` produces a `route_blocked` event and the truck idles for the rest of the shift. |
| C7 normality | `truncated_normal(μ, σ) := max(0.1, normal(μ, σ))`. |
| C8 dispatch | At each post-loading dispatch, pick `argmin(loaders, key=expected_total_time(loader))`; tie-break first-listed (deterministic). |
| C9 cycle counting | A "cycle" begins at dispatch (or PARK at t=0) and ends at the *next* dispatch. The last cycle of the shift may be partial and is excluded from cycle-time mean. |
