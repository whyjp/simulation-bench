---
skill_name: theseus-orchestrator
skill_version: 0.9.15
phase: 14-handoff
fingerprint: sha256:hx14-v0915-cold01
prev_fingerprint: sha256:qg09-v0915-cold01
created_at: 2026-05-04T11:32:30Z
---

# Phase 14 — Handoff

## Summary

`shipoftheseus-v0915-cold01` matches the predecessor's perfect scorecard
(53/53 automated, 6/6 behavioural) and adds four substantive improvements.

## Final scorecard

| Metric | Value |
| --- | --- |
| Automated checks (evaluator) | **53 / 53** |
| Pass rate | **1.0** |
| Behavioural checks | **6 / 6** (all green) |
| Test suite | **12 / 12** (5 files) |
| Wall-clock runtime | **4.80 s** (vs 60 s cap) |
| Python LoC (code) | **1025** |
| Python file count | 15 |
| Submission file count | 33 |
| Branch | `submission/2026-05-04-shipoftheseus-v0915-cold01` |

## Scenario t/h means

| Scenario | t/h | total tonnes |
| --- | ---: | ---: |
| baseline (8 trucks) | 1621.67 | 12 973.3 |
| trucks_4 | 989.58 | 7 916.7 |
| trucks_12 | 1687.08 | 13 496.7 |
| ramp_upgrade | 1627.50 | 13 020.0 |
| crusher_slowdown | 857.50 | 6 860.0 |
| ramp_closed | 1623.75 | 12 990.0 |

## v0915 differentiators vs v0914

1. **Capacity-bounded-edge bottlenecks**. `top_bottlenecks` now spans crusher,
   loaders, and capacity-bounded edges — top-5 by utilisation. Reveals that
   `E05_TO_CRUSH` (the crusher approach, capacity 1) is the next-tier
   bottleneck after the crusher and loaders, ahead of the much-discussed
   narrow ramp E03.
2. **Multi-stream RNG**. Each replication's master seed is forked into three
   substreams (`load`, `dump`, `travel`) via `numpy.random.SeedSequence.spawn(3)`
   so changing one stochastic dial does not perturb the others. CRN-friendly
   for paired comparisons in future analyses.
3. **Schema-validated `summary.json`**. New `tests/test_schema.py` validates
   the produced summary against `benchmarks/.../expected/summary_schema.json`
   using `jsonschema`. Caught and fixed a real schema mismatch during sprint 02
   (nested CIs in fields the schema declared as numbers).
4. **Reachability validation gate**. `Topology.validate_reachability` runs at
   each scenario start and raises a clear `RuntimeError` if any (start, loader)
   or (loader, CRUSH) path is missing. Replaces silent zero-throughput failure
   modes.

## What was kept the same

- Domain-first module decomposition (chosen over adapter-first U2 and
  stochastic-rigorous U3 in the universe tournament).
- `nearest_available_loader` dispatching with shortest-expected-cycle tie-break.
- Truncated normal load/dump times clamped to [0.5x, 2x] mean.
- Mean-preserving lognormal travel-time noise.
- Per-(scenario, replication) seed scheme.
- 30 replications per scenario, 8-hour shift, 30-min drain.

## Reproduction

```bash
cd submissions/2026-05-04__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__shipoftheseus-v0915-cold01

python -m pytest tests/ -q
python run_experiment.py

cd ../..
python harness/measure_run.py \
  --submission-dir submissions/2026-05-04__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__shipoftheseus-v0915-cold01 \
  --command "python run_experiment.py" \
  --metrics-out submissions/2026-05-04__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__shipoftheseus-v0915-cold01/run_metrics.json

python harness/evaluate_submission.py \
  --benchmark-dir benchmarks/001_synthetic_mine_throughput \
  --submission-dir submissions/2026-05-04__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__shipoftheseus-v0915-cold01 \
  --outputs-dir submissions/2026-05-04__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__shipoftheseus-v0915-cold01/outputs \
  --run-metrics submissions/2026-05-04__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__shipoftheseus-v0915-cold01/run_metrics.json \
  --report-out submissions/2026-05-04__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__shipoftheseus-v0915-cold01/results/evaluation_report.json
```

## Open follow-ups

- Run the proposed scenarios `trucks_10_ramp_upgrade` and `crusher_upgrade`
  to confirm bottleneck migration predictions.
- Add stochastic truck breakdowns (Poisson MTBF) to test resilience to
  availability < 1.0.
- Replace symmetric truncated normal with lognormal for load/dump tails.

## Trace location

All 15-phase artefacts at `.ShipofTheseus/synthetic_mine_throughput_v0915_cold01/`
in this repo.
