---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.22
phase: "04"
phase_name: verification
grade: G4
fingerprint: "P04-verification-2026-05-05-001-mine-g4"
prev_fingerprint: "P04-stack-2026-05-05-001-mine-g4"
created_at: "2026-05-05T00:05:15Z"
---

# Phase 04 — Verification contract

## Internal verification (during phase 09 quality gate)

| Gate | Command | Pass criterion |
| ---- | ------- | -------------- |
| G1 imports | `python -c "import mine_sim"` | exit 0 |
| G2 unit tests | `python -m unittest discover -v tests` | all green |
| G3 baseline run | `python run_experiment.py --scenario baseline --replications 3 --quick` (smoke) | exit 0, summary.json contains baseline scenario |
| G4 full run | `python run_experiment.py` | exit 0, all 6 scenarios in outputs |
| G5 invariants | I1 (mass conservation), I2 (resource exclusivity), I3 (monotonic time), I4 (bounded queue), I5 (no-deadlock on ramp_closed) | runtime asserts during full run |
| G6 schema check | `python -c "from mine_sim.summary_schema import validate; validate('outputs/summary.json')"` | exit 0 |
| G7 behavioural sanity | manual: trucks_12 > trucks_4; ramp_upgrade ≥ 0.95 × baseline; crusher_slowdown < baseline; ramp_closed ≤ 1.05 × baseline | from harness/evaluate_submission.py |

## External verification (phase 10 sprint loop / phase 14 handoff — invoked via evaluate-submission skill)

```bash
python harness/measure_run.py \
  --submission-dir submissions/<folder>/ \
  --command "python run_experiment.py" \
  --metrics-out submissions/<folder>/run_metrics.json

python harness/evaluate_submission.py \
  --benchmark-dir benchmarks/001_synthetic_mine_throughput \
  --submission-dir submissions/<folder>/ \
  --outputs-dir submissions/<folder>/outputs \
  --report-out submissions/<folder>/results/evaluation_report.json
```

Final: zero-context Opus subagent invokes `evaluate-submission` skill — produces `evaluation_report.json` automated checks + (per user prompt) zero-context rubric review.
