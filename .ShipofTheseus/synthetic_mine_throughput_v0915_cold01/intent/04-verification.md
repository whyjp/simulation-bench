---
skill_name: theseus-orchestrator
skill_version: 0.9.15
phase: 04-verification
fingerprint: sha256:vf04-v0915-cold01
prev_fingerprint: sha256:st04-v0915-cold01
created_at: 2026-05-04T11:17:30Z
---

# Phase 04 — Verification contract

## Layered verification ladder

1. **Static (zero-runtime)**
   - python -m py_compile on every module
   - Required output files exist after `run_experiment.py`
   - results.csv has required columns; event_log.csv has required columns
   - summary.json conforms to `expected/summary_schema.json`

2. **Functional (pytest)**
   - `tests/test_topology.py` — graph build, reachability, edge override correctness
   - `tests/test_conservation.py` — tonnes counted only on dump_end, utilisations ∈ [0, 1]
   - `tests/test_repro.py` — same seed → identical totals
   - `tests/test_analytical.py` — baseline t/h ≤ crusher analytical bound (1714 t/h) AND ≥ 0.85 × bound
   - `tests/test_schema.py` — summary.json validates against `expected/summary_schema.json`

3. **Behavioural (Simulation Bench evaluator)**
   - Six behavioural checks in `expected/scoring_rules.yaml`:
     - `trucks_12_gt_trucks_4`
     - `baseline_gt_trucks_4`
     - `ramp_upgrade_ge_baseline` (≥ 0.95 × baseline)
     - `crusher_slowdown_lt_baseline`
     - `ramp_closed_le_baseline` (≤ 1.05 × baseline)
     - `truck_count_saturation_plausible` (8→12 marginal ≤ 1.25 × 4→8 marginal)

4. **Operational (run_metrics.json)**
   - `runtime_seconds` ≤ 60 (predecessor was 4.6 s — large headroom)
   - `return_code == 0`, `timed_out == false`
   - `python_file_count` ≤ 20 (predecessor 14)
   - `code_lines` ≤ 1500 (predecessor 892)

## Stop-the-line conditions

- Any required output file missing → halt, fix, re-run
- Any behavioural check failing → halt, root-cause via Phase 11 bisect, repair, re-run
- Any test failing → halt, fix, re-run

## Evidence

`results/evaluation_report.json` is the canonical evidence ledger. Target: `passed == total` and `pass_rate == 1.0`.
