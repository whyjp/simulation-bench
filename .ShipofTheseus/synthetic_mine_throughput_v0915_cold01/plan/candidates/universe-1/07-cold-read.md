---
skill_name: theseus-orchestrator
skill_version: 0.9.15
phase: 06-universe-1-cold-read
fingerprint: sha256:u1c-v0915-cold01
prev_fingerprint: sha256:u1p-v0915-cold01
created_at: 2026-05-04T11:19:00Z
---

# Universe 1 — Cold re-read

## Predicted runtime

- Per replication: ≈ 50 ms (8 trucks × ~17 cycles × small SimPy event loop)
- Full sweep (180 reps): ≈ 5–10 s on a developer laptop

## Predicted scorecard

| Check | Predicted |
| --- | --- |
| All 5 required output files | pass |
| All 6 scenarios in summary.json | pass |
| All 5 metric keys per scenario | pass |
| All 5 results.csv columns | pass |
| All 5 event_log.csv columns | pass |
| trucks_12_gt_trucks_4 | pass |
| baseline_gt_trucks_4 | pass |
| ramp_upgrade_ge_baseline | pass |
| crusher_slowdown_lt_baseline | pass |
| ramp_closed_le_baseline | pass |
| truck_count_saturation_plausible | pass (subject to noise; CV 0.10 should keep saturation visible) |

## Risk register

1. `truck_count_saturation_plausible` — relies on 8→12 marginal ≤ 1.25 × 4→8 marginal. With crusher at 0.95 baseline and 0.99 at trucks_12, the marginal will be small. **Risk: low**.
2. `ramp_upgrade_ge_baseline` — both should give ≈ 1620 t/h. If RNG noise is unlucky, ramp_upgrade may dip to 0.94 × baseline and fail (need ≥ 0.95). **Mitigation**: 30 reps and CV 0.10 keeps the noise band tight; passed in v0914.
3. `ramp_closed_le_baseline` — bypass routing should be slower; if unlucky, throughput could exceed baseline. **Mitigation**: bypass adds 3 extra edges and ~200 m extra so deterministic time is strictly larger.
