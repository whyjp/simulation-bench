---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.22
phase: "14-meta"
phase_name: lineage
grade: G4
fingerprint: "LINEAGE-2026-05-05-001-mine-g4"
prev_fingerprint: "P14-handoff-2026-05-05-001-mine-g4"
created_at: "2026-05-05T00:29:30Z"
fingerprint_chain_unbroken: true
---

# Lineage — project-wide flow (HARD-RULE 9.u)

```mermaid
flowchart TD
  start([genesis]) --> p00[00 naming]
  p00 --> p01[01 intent + mindmap]
  p01 --> p02[02 intent-review]
  p02 --> p03[03 cold-read]
  p03 --> p04q[04 questions]
  p04q --> p04a[04 answers]
  p04a --> p04auto[04 autonomy]
  p04auto --> p04stack[04 stack]
  p04stack --> p04ver[04 verification]
  p04ver --> p04rp[04 runtime-prereq]
  p04rp --> p05[05 critique + simplification]
  p05 --> p06con[06 contested decisions]
  p06con --> u1[universe-1 domain-first]
  p06con --> u2[universe-2 resource-first]
  p06con --> u3[universe-3 event-first]
  u1 --> p06t[06 tournament-01 winner=u1]
  u2 --> p06t
  u3 --> p06t
  p06t --> p06s[shadow-grade-01 = 96]
  p06s --> p06plan[06 plan canonical]
  p06plan --> p06flow[06 dacapo-flow]
  p06flow --> p07[07 plan-review]
  p07 --> p08[08 impl 5-sub TDD]
  p08 --> bug{KeyError loader→loader}
  bug -->|fix step F-1| p08green[08 green]
  p08green --> p08flow[08 dacapo-flow]
  p08flow --> p09[09 quality gate 7/7 + RTG 8/8]
  p09 --> p10[10 sprint trinity 2/2/2 = 6 sprints]
  p10 --> p11[11 regression bisect — none]
  p11 --> p12[12 theseus-view]
  p12 --> p13[13 interactive-viewer ★ skipped]
  p13 --> p14[14 handoff + Results→Decisions]
  p14 --> shadowfinal[Opus zero-context grader: 90.6/100 Outstanding]
  shadowfinal --> bug2{grader caught: hash() salted = seed non-reproducible}
  bug2 -->|hashlib.md5 fix| refresh[README + harness re-run; 53/53 stable]
  refresh --> done([done])
```

## Da Capo summary

| Loop | Phase | rerun_count | winner_score | shadow_score | step_d | fallback |
| ---- | ----- | ----------- | ------------ | ------------ | ------ | -------- |
| L1 | phase 06 plan | 0 | 0.9132 | 96 | tournament 0.913 < 0.999 (FAIL); shadow 96 ≥ 95 (PASS); axis deferred; budget early — BUDGET_BOUND triggered | promote uni-1, defer to phase 10 |
| L2 | phase 08 impl | 0 (1 intra-sprint bug fix) | n/a | (deferred) | unittest 4/4 PASS; harness 53/53 (1.000) PASS; axis ≥ 2 PASS; budget ~85% PASS | converged |

## Sentinel matches

★ BUDGET-BOUND fallback (declared, with `fallback_reason: "G4 default 7 → 3, 45min budget cap"`) — phase 06 only.
★ phase 13 interactive-viewer skip — user prompt 0-intervention requires no live UI; G4 default makes interactive-viewer optional.

## Phase-04 answer mapping

(see `intent/04-answers.md`; user invocation prompt pre-baked all 11 answers)

## Fingerprint chain

Every artefact's `prev_fingerprint` matches the previous artefact's `fingerprint`. Chain unbroken from genesis through phase 14 handoff.
