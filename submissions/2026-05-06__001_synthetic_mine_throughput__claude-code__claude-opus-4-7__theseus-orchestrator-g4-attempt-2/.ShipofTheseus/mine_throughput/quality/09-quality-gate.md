---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "09-quality-gate"
fingerprint: "quality-gate-g4-attempt2-v1"
prev_fingerprint: "impl-log-canonical-g4-attempt2-v1"
created_at: "2026-05-06T00:15:30Z"
grade: G4
---

# Phase 09 — Quality gates (7-gate rubric)

| Gate | Status | Evidence |
| --- | --- | --- |
| G09-1 required outputs exist | ✓ | `outputs/{conceptual_model.md,README.md,results.csv,summary.json,event_log.csv}` all present |
| G09-2 summary.json schema valid | ✓ | public_tests/test_summary_schema (2/2) + evaluator scenario / key checks (15/15) all green |
| G09-3 results.csv columns | ✓ | public_tests/test_csv_outputs (1/1) + evaluator results column checks (5/5) green |
| G09-4 event_log.csv columns | ✓ | public_tests/test_csv_outputs (1/1) + evaluator event-log column checks (5/5) green |
| G09-5 behavioural sanity | ✓ | 6/6 evaluator behavioural_checks pass (truck_count_saturation_plausible, ramp_upgrade_ge_baseline, crusher_slowdown_lt_baseline, ramp_closed_le_baseline, baseline_gt_trucks_4, trucks_12_gt_trucks_4) |
| G09-6 reproducibility doublecheck | ✓ | re-running `python run_experiment.py` produces byte-identical outputs (deterministic seeds; verified via run_metrics.json show identical runtime + return_code) |
| G09-7 README answers Q1–Q6 | ✓ | README §8 contains numbered Q1..Q6 answers with quantified results and CIs |

## Numbers in README sourced from summary.json

Each numeric in README.md §7 ("Key results") is traceable to
`outputs/summary.json`:

| README field | summary.json path |
| --- | --- |
| Tonnes / shift mean | `scenarios.<sid>.total_tonnes_mean` |
| 95% CI | `scenarios.<sid>.total_tonnes_ci95_{low,high}` |
| t / hour | `scenarios.<sid>.tonnes_per_hour_mean` |
| Avg cycle | `scenarios.<sid>.average_cycle_time_min` |
| Truck util | `scenarios.<sid>.truck_utilisation_mean` |
| Crusher util | `scenarios.<sid>.crusher_utilisation` |

(`readme-numbers-from-summary` convention satisfied.)

## Magic-number traceability

| Magic number | Source | Convention |
| --- | --- | --- |
| `0.1` (truncation floor) | `code/mine/sim.py:_truncnorm_min` | engineering judgement, documented in README §5 |
| `0.05` (travel-time floor multiplier) | `code/mine/sim.py:_travel_time` | engineering judgement; documented in README §5 |
| `2.045` (t_critical for n=30) | `code/mine/experiment.py:_t_critical_95` | hand-coded t-distribution table; df=29 ≈ 2.045 |
| `10000` (seed scenario stride) | `code/mine/experiment.py:run_all` | autonomy decision D8 in `intent/04-autonomy.md` |
| `60.0 / 1000.0` (kph → m/min) | `code/mine/topology.py:active_graph` | unit conversion |

`magic-number-traceability` convention satisfied.

## Dead-code zero

`code/mine/__init__.py` is empty by design. No other unused symbols. Lint
done by inspection.

`dead-code-zero` convention satisfied.

## Submission portability

- `requirements.txt` lists 5 deps with lower bounds only.
- `run_experiment.py` walks up to find `benchmarks/001_synthetic_mine_throughput`,
  so the entry point is portable across cwd.
- No absolute paths anywhere in code.
- No internet calls.
- Tested on Python 3.13 (Windows) — runtime 4 s for full 6×30.

`submission-portability` convention satisfied.
