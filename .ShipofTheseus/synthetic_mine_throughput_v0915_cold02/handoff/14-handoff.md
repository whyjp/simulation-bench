---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.16
phase: "14-handoff"
project: synthetic_mine_throughput_v0915_cold02
fingerprint: sha256-handoff-v0915-cold02
prev_fingerprint: sha256-sprint03-report-v0915-cold02
created_at: 2026-05-04T00:00:38Z
---

# Phase 14 — Handoff

## Status

🟢 **Green.** Benchmark `001_synthetic_mine_throughput` solved with
shipoftheseus harness v0.9.16 in cold-02 attempt.

## What was delivered

Submission folder: `submissions/2026-05-04__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__shipoftheseus-v0915-cold02/`

```
README.md                      — install / run / interpret + decision answers
requirements.txt
run_experiment.py              — entry point
run_metadata.json              — agent / model / platform descriptor
token_usage.json               — placeholder (not measured here)
submission_manifest.yaml       — manifest per templates/
evaluation_report.json         — harness/evaluate_submission output
run_metrics.json               — harness/measure_run output
mine_sim/
  topology.py · scenario.py · routing.py · model.py
  experiment.py · metrics.py · io_outputs.py
outputs/
  conceptual_model.md · README.md · results.csv · summary.json · event_log.csv
```

## Headline results (30 reps × 6 scenarios)

| Scenario | Mean tonnes | 95 % CI |
|----------|------------:|---------|
| baseline | 12 520 | [12 450, 12 590] |
| trucks_4 | 7 687 | [7 655, 7 719] |
| trucks_12 | 12 830 | [12 743, 12 917] |
| ramp_upgrade | 12 653 | [12 569, 12 738] |
| crusher_slowdown | 6 490 | [6 429, 6 551] |
| ramp_closed | 12 440 | [12 379, 12 501] |

## Verifier evidence

- `harness/evaluate_submission.py` → 53 / 53 automated checks pass
  (output files, schema, results columns, event-log columns,
  6 behavioural checks).
- `harness/measure_run.py` → runtime 3.81 s, return code 0, not timed
  out.
- Replications use deterministic seeds, so the result is bit-reproducible
  across re-runs on the same Python build.

## Operator decision answers (one-line each)

1. Baseline ≈ 12 520 t / shift (1 565 t/h).
2. Bottlenecks: narrow ramp E03_UP and crusher (in that order on baseline; crusher dominates above 8 trucks).
3. More trucks: marginal — system is saturated at the crusher.
4. Upgrade ramp: marginal — crusher remains the binding constraint.
5. Slower crusher: throughput collapses by ~48 % — protect the crusher.
6. Closed ramp: negligible loss thanks to bypass route via J7/J8.

## Known gaps and follow-ups

- `topology.png` was not produced (optional).
- Token usage was not instrumented; `token_usage.json` carries nulls
  (the harness writes its own measurement when supplied via
  `--token-usage`).
- Tests folder is sparse — sanity smoke only.
- Maintenance bay and waste dump are not exercised by the dispatch
  policy in any of the six required scenarios.

## How to reproduce

```bash
git checkout submission/2026-05-04-shipoftheseus-v0915-cold02
cd submissions/2026-05-04__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__shipoftheseus-v0915-cold02
python -m pip install -r requirements.txt
python run_experiment.py
# from repo root:
python harness/evaluate_submission.py \
  --benchmark-dir benchmarks/001_synthetic_mine_throughput \
  --submission-dir submissions/2026-05-04__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__shipoftheseus-v0915-cold02 \
  --outputs-dir submissions/2026-05-04__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__shipoftheseus-v0915-cold02/outputs \
  --report-out submissions/2026-05-04__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__shipoftheseus-v0915-cold02/evaluation_report.json
python harness/measure_run.py \
  --submission-dir submissions/2026-05-04__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__shipoftheseus-v0915-cold02 \
  --command "python run_experiment.py" \
  --metrics-out submissions/2026-05-04__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__shipoftheseus-v0915-cold02/run_metrics.json
```
