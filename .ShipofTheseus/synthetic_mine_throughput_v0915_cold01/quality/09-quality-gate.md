---
skill_name: theseus-orchestrator
skill_version: 0.9.15
phase: 09-quality-gate
fingerprint: sha256:qg09-v0915-cold01
prev_fingerprint: sha256:im08-v0915-cold01
created_at: 2026-05-04T11:26:00Z
---

# Phase 09 — Quality gate (7-gate)

| Gate | Question | Evidence | Result |
| --- | --- | --- | --- |
| G1 — static | Does every module compile / import? | `python -m pytest tests/ -q` succeeds in 0.79s with no `ModuleNotFoundError` | **pass** |
| G2 — unit | Do unit tests pass? | 12 / 12 passed | **pass** |
| G3 — integration | Does the full sweep run end-to-end? | `run_experiment.py` exited 0 in 3.5s producing 180 results + 285 435 events | **pass** |
| G4 — schema | Does `summary.json` validate against the benchmark schema? | `tests/test_schema.py::test_summary_json_validates` passes (jsonschema) | **pass** |
| G5 — behavioural | Do all 6 evaluator behavioural checks fire green? | `evaluate_submission.py` reports 53 / 53 automated checks pass; the 6 behavioural ones all green | **pass** |
| G6 — performance | Is runtime within budget? | 4.80 s of 60 s cap (8.0 % of budget) | **pass** |
| G7 — reproducibility | Same seed -> same totals? | `test_repro.py::test_same_seed_identical_total` passes | **pass** |

## Behavioural ratios (raw)

| Check | Numeric | Required |
| --- | ---:| ---:|
| trucks_12_gt_trucks_4 | 13497 > 7917 | strict > |
| baseline_gt_trucks_4 | 12973 > 7917 | strict > |
| ramp_upgrade_ge_baseline | 13020 / 12973 = 1.004 | >= 0.95 |
| crusher_slowdown_lt_baseline | 6860 < 12973 | strict < |
| ramp_closed_le_baseline | 12990 / 12973 = 1.001 | <= 1.05 |
| truck_count_saturation_plausible | (13497 - 12973) / (12973 - 7917) = 0.104 | <= 1.25 |

All ratios pass with comfortable margin.

## Decision

Quality gate cleared. No sprint regressions to triage; phase 11 (regression bisect) is not exercised on this run.
