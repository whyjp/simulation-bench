---
skill_name: theseus-orchestrator
skill_version: 0.9.15
phase: 07-plan-review
fingerprint: sha256:pr07-v0915-cold01
prev_fingerprint: sha256:u3c-v0915-cold01
created_at: 2026-05-04T11:19:45Z
---

# Phase 07 — Plan re-understanding (post-tournament)

## Decision lock

Selected: **Universe 1 (domain-first)**, augmented with U3's multi-stream RNG and U2's schema-validation test.

## Risks revisited

| Risk | Status | Mitigation |
| --- | --- | --- |
| `ramp_upgrade_ge_baseline` could fail at noise edge | low | 30 reps × CV 0.10; v0914 passed at 0.998 ratio |
| `truck_count_saturation_plausible` could fail | low | crusher saturates at trucks_12 (≥ 0.99 util in v0914) |
| Bypass faster than ramp under closure | low | bypass has 3 extra edges; deterministic ramp closed cycle ≥ baseline cycle |
| Schema mismatch | mitigated | `tests/test_schema.py` is new in v0915 |
| Bottleneck output too narrow | mitigated | edge utilisation in `top_bottlenecks` (v0915 widening) |

## TODO DAG ratification

T-001 → T-002 → T-004 → T-006 → T-007 → T-009 → T-018 → T-019 is the critical path.

T-003, T-005, T-008 are independent and can build in parallel with T-002 / T-004 / T-006.

T-010..T-014 are tail-end and parallel.

## Build order

1. Self-contained data copy (T-001)
2. Topology + scenario loader + event log (T-002, T-003, T-005)
3. Resources (T-004)
4. Entities (T-006)
5. Experiment (T-007)
6. Analysis (T-008)
7. CLI (T-009)
8. Tests (T-010..T-014)
9. Conceptual + README + metadata (T-015..T-017)
10. Run + measure + evaluate (T-018, T-019)
