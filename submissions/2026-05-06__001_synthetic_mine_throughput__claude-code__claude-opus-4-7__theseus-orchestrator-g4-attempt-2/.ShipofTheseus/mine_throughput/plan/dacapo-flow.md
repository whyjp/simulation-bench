---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "06-dacapo-flow"
fingerprint: "dacapo-flow-g4-attempt2-v1"
prev_fingerprint: "dacapo-01-g4-attempt2-v1"
created_at: "2026-05-06T00:12:15Z"
grade: G4
---

# Da Capo flow — Phase 06

```mermaid
sequenceDiagram
    participant orch as orchestrator
    participant u1 as universe-1
    participant u2 as universe-2
    participant u3 as universe-3
    participant u4 as universe-4
    participant t1 as tournament-01
    participant t2 as tournament-02
    participant dc as dacapo-rerun-01
    orch->>u1: write plan + cold-read
    orch->>u2: write plan + cold-read
    orch->>u3: write plan + cold-read
    orch->>u4: write plan + cold-read
    orch->>t1: tournament round 1 (4 universes)
    t1-->>orch: winner = u1 (margin 6)
    orch->>t2: tournament round 2 (u1 vs u2 with reviewability weight)
    t2-->>orch: winner = u1 confirmed
    orch->>dc: distill cross-universe lessons L1–L3
    dc-->>orch: amended plan (queue snapshot + closed dispatcher + analytical check)
    orch->>orch: emit canonical plan/06-plan.md (= u1 plan)
```

## Timeline

| t (rel) | Step | Artefact |
| --- | --- | --- |
| 0 | meta + plan-skeletons for u1..u4 | candidates/universe-{1..4}/{meta,06-plan,07-cold-read}.md |
| +1 | tournament-01 | plan/tournament-01.md |
| +1.5 | tournament-02 | plan/tournament-02.md |
| +2 | dacapo-rerun-01 | plan/dacapo-rerun-01.md |
| +2.5 | canonical 06-plan.md (= u1 plan with deltas folded in) | plan/06-plan.md |
| +3 | shadow grade | plan/shadow-grade-01.json |
