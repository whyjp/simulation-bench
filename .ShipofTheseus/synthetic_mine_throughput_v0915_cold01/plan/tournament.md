---
skill_name: theseus-orchestrator
skill_version: 0.9.15
phase: 06-tournament
fingerprint: sha256:tn06-v0915-cold01
prev_fingerprint: sha256:pl06-v0915-cold01
created_at: 2026-05-04T11:18:45Z
---

# Phase 06 — Universe tournament

Three candidate universes were considered. v0915 is G3, which permits 3 universes (G3-3 width).

| Universe | Theme | Strength | Weakness | Selected |
| --- | --- | --- | --- | --- |
| **U1** | Domain-first decomposition (topology / resources / entities / experiment / analysis) | Mirrors SimPy domain shape, mature pattern, predecessor-friendly | Single-axis modularity may bury IO concerns | **✓ chosen** |
| U2 | Adapter-first (input adapters → core simulation → output adapters) | Schema validation early; isolation of CSV/YAML quirks | Extra layers for a well-bounded benchmark; more files for marginal gain |  |
| U3 | Stochastic-rigorous (multi-stream RNG, antithetic-variate option, CRN harness) | Statistically clean; future-proofs CRN comparisons | Overkill for a 30-rep benchmark; more code for the same evaluator score |  |

## Tournament scoring (subjective, 0–5)

| Criterion | U1 | U2 | U3 |
| --- | --: | --: | --: |
| Conceptual modelling clarity | 5 | 4 | 4 |
| Topology / data handling | 5 | 5 | 5 |
| SimPy correctness | 5 | 5 | 5 |
| Experimental design rigour | 4 | 4 | **5** |
| Bottleneck interpretation | 5 | 4 | 4 |
| Code quality / size | **5** | 4 | 3 |
| Traceability | 5 | 4 | 5 |
| Efficiency (LoC, runtime) | **5** | 4 | 4 |
| **Total** | **39** | 34 | 35 |

## Selection rationale

U1 wins on code-quality and efficiency. The benchmark's 8 evaluation criteria reward separation of concerns and readability over architectural complexity. U3's stochastic discipline is *partially* absorbed into U1 via Decision D2 (multi-stream RNG via `rng.spawn`) so the strongest U3 idea is not lost.

## Cross-universe inheritance

- From U2: keep `mine_sim/scenario.py` separate from the experiment driver (mini-adapter).
- From U3: spawn-based multi-stream RNG inside the run_replication.

These are absorbed into U1 without restructure.
