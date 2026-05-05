---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "08-dacapo-rerun-impl-01"
fingerprint: "dacapo-impl-01-g4-attempt2-v1"
prev_fingerprint: "tourney-impl-01-g4-attempt2-v1"
created_at: "2026-05-06T00:14:45Z"
grade: G4
---

# Da Capo rerun — Implementation round 1

After the first smoke (1 rep baseline), `truck_utilisation_mean = 0.0` was
observed despite plausible throughput — clear regression vs intended
semantics.

## Lessons distilled

- L-Impl-1: SimPy halts coroutines *mid-yield* at `env.run(until=h)`. Any
  state update placed *after* the truck's main `while True` loop is
  unreachable when the loop is currently inside a `yield`. Therefore: do
  not rely on post-loop accumulation; accumulate metrics incrementally
  alongside every `yield env.timeout(...)`.
- L-Impl-2: The "narrow ramp is the bottleneck" framing in the metadata is
  *misleading* under the modelled cycle. Trucks only descend the ramp at
  shift start; thereafter they cycle in the upper haul network. Therefore:
  the README must explicitly explain this finding rather than assume the
  data label is operational.

## Step F-G detail

| Step | Action | Result |
| --- | --- | --- |
| F | Patch `_traverse`, `truck_process` to accumulate `truck_busy[id] += dur` after each yield | sim.py edits applied |
| G | Re-run smoke + full | smoke util 0.76, full mean util 0.763 |

Implementation passes regressed-then-fixed test. No further sprints required.
