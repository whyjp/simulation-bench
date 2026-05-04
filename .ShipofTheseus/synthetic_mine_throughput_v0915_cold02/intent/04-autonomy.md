---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.16
phase: "04-autonomy"
project: synthetic_mine_throughput_v0915_cold02
fingerprint: sha256-autonomy-v0915-cold02
prev_fingerprint: sha256-answers-v0915-cold02
created_at: 2026-05-04T00:00:06Z
---

# Phase 04 — Autonomy declaration

The orchestrator runs in **fully autonomous mode** after this phase.
No further user interrupts are permitted except for the security guard
(real-secret-in-git detection — N/A here).

## Autonomy budget

- Iterations: up to 3 sprints (G3 cap).
- Time budget: bounded by harness `--timeout-seconds 2700` for `measure_run.py`.
- Output budget: ≤ 50 MB submission folder (event_log can be large).

## Drift policy

If during phases 06–08 a chosen approach (e.g., shortest-time routing)
proves infeasible, document the drift in `intent/05-decisions.md` and
proceed with the second-best option from Q-D2 alternatives.

## Stop conditions

- All 18 automated checks pass + all behavioural checks pass → success.
- 3 sprints exhausted with checks failing → emit `quality/09-quality-gate.md`
  with failure summary and proceed to handoff.
- Critical bug (ImportError, infinite loop, secrets in git) → halt + handoff.
