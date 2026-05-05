---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "04-verification"
fingerprint: "verification-g4-attempt2-v1"
prev_fingerprint: "stack-g4-attempt2-v1"
created_at: "2026-05-06T00:05:15Z"
grade: G4
---

# Phase 04 — Verification protocol

## Layered verification

1. **Self-checks during impl (phase 08)**:
   - `python -c "from mine.topology import load_topology; load_topology('benchmarks/.../data')"` smoke-import.
   - 1-replication baseline run completes < 30 s of wall-clock.
2. **Phase 09 quality gates (rubric)**:
   - All public_tests pass: `pytest benchmarks/001_synthetic_mine_throughput/public_tests/`.
   - All required output files present in `outputs/`.
   - summary.json has all 6 required scenarios + required keys.
3. **Phase 10 sprint loop (post-impl)**:
   - `harness/evaluate_submission.py` automated check pass-rate ≥ baseline (target = 100%; minimum = behavioural sanity all green).
   - `harness/measure_run.py` produces a run_metrics.json with `return_code: 0`.
4. **Final scoring (Phase 14 handoff → external Opus subagent)**:
   - `evaluate-submission` skill in a fresh Opus context — zero inherited
     conversation. The subagent reads only the submission folder + benchmark
     prompt, runs the harness scripts, and writes a rubric verdict.

## Self-rating prohibition

Per HARD-RULE feedback memory `feedback_theseus_phase_integrity.md`, this
orchestrator does not self-rate. The shadow-grader convention requires an
external zero-context evaluator; we delegate that to the user's directed
`evaluate-submission` skill.
