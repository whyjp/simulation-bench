---
skill_name: theseus-orchestrator
skill_version: 0.9.15
phase: 02-review
fingerprint: sha256:rv02-v0915-cold01
prev_fingerprint: sha256:in01-v0915-cold01
created_at: 2026-05-04T11:15:30Z
---

# Phase 02 — Intent review

## Self-review of phase 01

| Question | Answer |
| --- | --- |
| Is the goal one sentence? | Yes — single throughput sim with full required artefacts. |
| Are the inputs and outputs unambiguous? | Yes — files enumerated and tied to the prompt. |
| Are the success criteria testable? | Yes — evaluator checks every behavioural ratio and required column. |
| Is the scope creep risk identified? | Yes — animation/visualisation are explicitly optional and second-tier. |
| Does the grade match observed difficulty? | G3 fits — the work spans 8–10 modules and ≥4 disciplines, but the 6-scenario sweep is well-bounded. |

## Risks to call out before plan

1. **Behavioural check `truck_count_saturation_plausible`** is non-trivial — it requires that 8→12 marginal gain ≤ 1.25 × 4→8 gain. If the crusher is *too* binding, both could be small; if loaders are too tight, 8→12 could over-grow. Choose stochasticity carefully so saturation is visible.
2. **`ramp_closed_le_baseline`** — closure must not improve throughput. If the bypass is faster than the ramp, simple shortest-path Dijkstra may yield ≥ baseline. Mitigation: ensure the bypass is realistically slower (it is — 3+ extra edges) AND keep stochasticity tight enough that the noise band is ≤ 5 %.
3. **Reproducibility** — must be bit-stable per (scenario, replication). Use a seed scheme that does not collide across scenarios.
4. **Schema drift** — `summary.json` must include `replications`, `shift_length_hours`, `total_tonnes_mean`, `tonnes_per_hour_mean` per scenario. Don't omit aliases.
5. **Capacity-bound edges** — capacity ≤ 10 should become SimPy resources; capacity 999 must NOT (creates queue starvation noise).

## What v0915 should differ from v0914

(Cold-mode constraint: I have not read v0914 source, only the file inventory and the evaluator scorecard.)

- Add explicit **topology validation gate** at startup: every (start_node ↔ each loader) and (each loader ↔ CRUSH) must have a path under both baseline AND `ramp_closed`. Fail fast with a clear `RuntimeError` if not.
- Add **capacity-bounded edge utilisation** to `top_bottlenecks` so the answer to "what are the bottlenecks" is not crusher-loader-loader-only.
- Add **multi-stream RNG** (separate Generator instances per concern: load, dump, travel) so future CRN comparisons across scenarios are clean.
- Add **recommendation confidence map** to `conceptual_model.md` (Grade A/B/C tags per claim).
