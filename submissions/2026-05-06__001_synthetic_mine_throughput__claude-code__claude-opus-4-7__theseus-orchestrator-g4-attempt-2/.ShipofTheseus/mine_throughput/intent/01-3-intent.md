---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "01-3-intent (refresh-1 sub-3: failure modes)"
fingerprint: "intent-r1-3-g4-attempt2-v1"
prev_fingerprint: "intent-r1-2-g4-attempt2-v1"
created_at: "2026-05-06T00:06:30Z"
grade: G4
---

# Refresh-1.3 — Failure modes

| F# | Failure mode | Detection | Mitigation |
| --- | --- | --- | --- |
| F1 | Negative or zero service time from normal sampling | post-condition assert `t ≥ 0.1` | `max(0.1, sample)` clamp |
| F2 | Routing finds no path (e.g., misapplied closure) | `nx.NetworkXNoPath` | `route_blocked` event + truck idles; replication does not crash |
| F3 | Capacity-1 deadlock (would only happen if the same physical lane resource modelled both directions) | smoke test: 1 rep ramp_closed completes | We use *per-direction* Resources, so deadlock can't occur |
| F4 | summary.json schema drift (missing keys) | public_tests/test_summary_schema | strict builder with required-key list |
| F5 | event_log column drift | public_tests/test_csv_outputs | strict csv writer with explicit fieldnames list |
| F6 | Replication count off-by-one | unit assert `len(rows where scenario_id=X) == 30` | range(30) loop |
| F7 | Scenario inheritance YAML merge mistake | unit test: trucks_4 inherits baseline + truck_count=4 | deep merge function with explicit override semantics |
| F8 | Travel time = 0 (distance/speed singularity) | none expected (all distances ≥ 450 m, speeds ≥ 16 kph) | n/a but assert positive |
| F9 | RNG drift across scenarios | unit test: identical seed → identical event log | per-replication rng built fresh |
