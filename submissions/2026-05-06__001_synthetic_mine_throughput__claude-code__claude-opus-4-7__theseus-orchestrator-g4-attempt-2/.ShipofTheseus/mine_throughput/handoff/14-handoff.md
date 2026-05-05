---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "14-handoff"
fingerprint: "handoff-g4-attempt2-v1"
prev_fingerprint: "webview-g4-attempt2-v1"
created_at: "2026-05-06T00:16:30Z"
grade: G4
---

# Phase 14 — Handoff

## What was built

A SimPy discrete-event simulation of the synthetic mine haulage benchmark
(`benchmarks/001_synthetic_mine_throughput`), shipped as a portable
submission folder under
`submissions/2026-05-06__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__theseus-orchestrator-g4-attempt-2/`.

## Where to find the deliverables

| Deliverable | Path (relative to submission folder) |
| --- | --- |
| Entry point | `run_experiment.py` |
| Code package | `code/mine/{__init__.py,topology.py,scenarios.py,routing.py,sim.py,experiment.py}` |
| Outputs | `outputs/{conceptual_model.md,README.md,results.csv,summary.json,event_log.csv}` |
| Run metrics | `run_metrics.json` |
| Evaluator report | `results/evaluation_report.json` |
| Top-level docs | `README.md`, `conceptual_model.md` (copies of the canonical files in `outputs/`) |
| Phase artefacts | `.ShipofTheseus/mine_throughput/{naming,intent,plan,impl,quality,sprints,webview,handoff,timing}/` |

## Decision-mapping summary (results → decisions)

| Decision question | Answer | Lever |
| --- | --- | --- |
| Q1 baseline throughput | 12 317 t / 8 h shift (95% CI [12 232, 12 402]) | n/a |
| Q2 bottlenecks | Crusher (90% util) > L_S loader > L_N loader; ramp not operational bottleneck | crusher service rate |
| Q3 add more trucks | Saturates above 8 trucks (+3% from 8→12) | crusher cap |
| Q4 ramp upgrade | Negligible (<1%) | none |
| Q5 crusher slowdown | -48% throughput | crusher service rate (highest sensitivity) |
| Q6 ramp closed | Negligible at steady state | bypass distance only on initial dispatch |

## Status

| Gate | Status |
| --- | --- |
| Public tests | 5/5 ✓ |
| Evaluator automated checks | 53/53 ✓ |
| Behavioural sanity | 6/6 ✓ |
| Run return code | 0 |
| Runtime | 4 s (one full 6×30 pass) |
| Self-rating | none — delegated |

## Next step (final scoring, separate context)

Per `intent/04-verification.md`: a separate Opus subagent will be invoked
with the `evaluate-submission` skill and **zero inherited conversation
context**. That agent reads only `prompt.md`, the submission folder, and
runs the harness scripts; its rubric verdict is the canonical score.

The orchestrator does NOT score the run. Memory record
`feedback_theseus_phase_integrity.md` enforces this prohibition.
