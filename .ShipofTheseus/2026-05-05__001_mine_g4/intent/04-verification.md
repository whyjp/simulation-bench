---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.21
phase: 04-verification
fingerprint: verification-2026-05-05-001-mine-g4
prev_fingerprint: stack-2026-05-05-001-mine-g4
created_at: 2026-05-05T00:00:00Z
grade: G4
---

# 04 — Verification Strategy

1. **Static schema gates** — `harness/evaluate_submission.py` verifies required outputs, schema, and behavioural checks.
2. **Timed run** — `harness/measure_run.py --command "python run_experiment.py"` produces `run_metrics.json`.
3. **Public tests** — `pytest benchmarks/001_synthetic_mine_throughput/public_tests` against the produced outputs.
4. **Zero-context grader** — separate Opus subagent with the `evaluate-submission` skill, no shared conversation context, runs the 8-step pipeline + reviewer-form scoring.

Pass criteria for G4 grade:
- All 6 scenarios present.
- All 4 behavioural checks pass.
- `total_tonnes_mean[trucks_12] > total_tonnes_mean[trucks_4]`.
- `ramp_upgrade >= 0.95 * baseline`.
- `crusher_slowdown < baseline`.
- `ramp_closed <= 1.05 * baseline`.
- Saturation: `Δ(8→12) ≤ 1.25 * Δ(4→8)`.
