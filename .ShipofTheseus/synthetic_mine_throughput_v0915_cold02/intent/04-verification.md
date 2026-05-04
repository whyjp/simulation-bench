---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.16
phase: "04-verification"
project: synthetic_mine_throughput_v0915_cold02
fingerprint: sha256-verification-v0915-cold02
prev_fingerprint: sha256-stack-v0915-cold02
created_at: 2026-05-04T00:00:08Z
---

# Phase 04 — Verification

## Layer 1 — Static / structural

- All required output files present: `conceptual_model.md`, `README.md`,
  `results.csv`, `summary.json`, `event_log.csv`.
- `summary.json` validates against `expected/summary_schema.json`.
- `results.csv` has the 5 required columns plus extras.
- `event_log.csv` has the 5 required columns plus extras.

## Layer 2 — Functional / behavioural (from `evaluate_submission.py`)

- `trucks_12_gt_trucks_4` ✓
- `baseline_gt_trucks_4` ✓
- `ramp_upgrade_ge_baseline` (≥ 0.95×) ✓
- `crusher_slowdown_lt_baseline` ✓
- `ramp_closed_le_baseline` (≤ 1.05×) ✓
- `truck_count_saturation_plausible` ✓

## Layer 3 — Result quality (manual)

- 95% CIs reported for `total_tonnes_mean` and `tonnes_per_hour_mean`.
- `top_bottlenecks` populated with at least 2 entries (loader / crusher / ramp).
- `loader_utilisation` keyed by loader_id with values in [0,1].
- `crusher_utilisation` ∈ [0,1].
- `key_assumptions` and `model_limitations` non-empty arrays.

## Verification commands

```bash
# Run the experiment
python harness/measure_run.py \
  --submission-dir submissions/2026-05-04__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__shipoftheseus-v0915-cold02 \
  --command "python run_experiment.py" \
  --metrics-out submissions/2026-05-04__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__shipoftheseus-v0915-cold02/run_metrics.json

# Evaluate
python harness/evaluate_submission.py \
  --benchmark-dir benchmarks/001_synthetic_mine_throughput \
  --submission-dir submissions/2026-05-04__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__shipoftheseus-v0915-cold02 \
  --outputs-dir   submissions/2026-05-04__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__shipoftheseus-v0915-cold02/outputs \
  --report-out    submissions/2026-05-04__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__shipoftheseus-v0915-cold02/evaluation_report.json
```

## Stop on green

When all 18 automated checks + 6 behavioural checks pass → STOP.
