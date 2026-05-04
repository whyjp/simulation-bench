---
skill_name: theseus-orchestrator
skill_version: 0.9.15
phase: 05-decisions
fingerprint: sha256:dc05-v0915-cold01
prev_fingerprint: sha256:rt04-v0915-cold01
created_at: 2026-05-04T11:18:00Z
---

# Phase 05 — Critique → consolidated design decisions

## D1 — Module shape

Decision: Domain-first decomposition with seven modules: `topology`, `scenario`, `resources`, `entities`, `event_log`, `experiment`, `analysis`. CLI driver in `run_experiment.py`.

Rejected alternatives:
- Adapter-first (input adapters → core → output adapters). Rejected: more files for a single-script benchmark; SimPy domain shape is already the right primary axis.
- Monolithic (single `main.py`). Rejected: scoring criterion 6 favours separation of model / experiment / analysis / reporting.

## D2 — RNG strategy

Decision: One master `numpy.random.default_rng(seed)` per replication, with sub-streams via `rng.spawn(n_streams)` (numpy ≥ 1.26 supports SeedSequence). Streams: `rng_load`, `rng_dump`, `rng_travel`. This isolates load/dump perturbations from travel-time perturbations so common-random-numbers comparisons across scenarios (e.g. baseline vs ramp_upgrade) are clean.

Rationale: future analyses comparing scenarios via paired CRN gain power without changing the core API.

## D3 — Stochastic distributions

Decision:
- **Loading time**: truncated normal, clamp to `[0.5×mean, 2.0×mean]` (and `>= 0`)
- **Dumping time**: truncated normal, same clamp
- **Travel time**: deterministic `distance / speed` × multiplicative `exp(N(0, σ) − σ²/2)` (mean-preserving lognormal) with σ = `scenario.stochasticity.travel_time_noise_cv` (default 0.10)

## D4 — Dispatching

Decision: Nearest-available-loader scored by `expected (path_time + queue_wait)` where queue_wait = `(in_use + queued_count) × loader_mean_load_min`. Tie-break: shortest expected total cycle time (path + load + return path + dump). Recomputed each cycle so the dispatcher is dynamic.

## D5 — Routing

Decision: Shortest-time Dijkstra (`networkx.shortest_path` with `weight="weight"`) over the directed graph rebuilt per scenario after applying `edge_overrides` and removing `closed: true` edges. Path search uses deterministic edge weights (no noise) — reduces dispatch policy churn from rep-to-rep noise.

## D6 — Edge resource threshold

Decision: Edges with `capacity ≤ 10` get a `simpy.Resource(capacity=N)`. Capacity-999 edges traverse with no resource hold (queue starvation noise eliminated).

## D7 — Drain policy

Decision: New dispatches are blocked at `t >= shift_end_min`. In-flight cycles may continue up to `t >= shift_end_min + 30` (drain) before forced exit, but **tonnes are credited only on `dump_end` events**. This means partial cycles never count.

## D8 — Bottleneck output schema

Decision: `top_bottlenecks` lists *up to 5* resources, drawn from the union of {crusher, each loader, each capacity-bounded edge}. Score = `(utilisation_mean DESC, queue_min_mean DESC)`. v0915 widens this beyond v0914's "crusher + 2 loaders" presentation.

## D9 — Recommendation confidence

Decision: Conceptual-model section 13 tags every operational claim in §8/§9 with **A/B/C** (Direct evidence / Directional but magnitude-sensitive / Speculation or unrun). This makes the hallucination surface visible for downstream operator review.

## D10 — Test discipline

Decision: Five test files (matches Q-D test ladder). v0915 adds `test_schema.py` (jsonschema validation of summary.json) on top of v0914's four. Tests are independent of the long sweep — run with reduced replications.
