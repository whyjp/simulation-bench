---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "06-tournament-02"
fingerprint: "tourney-02-g4-attempt2-v1"
prev_fingerprint: "tourney-01-g4-attempt2-v1"
created_at: "2026-05-06T00:11:45Z"
grade: G4
---

# Tournament — Round 2 (blind re-run, two surviving universes)

Re-rating u1 and u2 only with explicit code-review-cost weighting (sprint-21
canonical-not-stub convention requires the winner to bear the canonical impl,
so weight on reviewability +50%).

| Criterion (×weight) | u1 | u2 |
| --- | --- | --- |
| Prompt fidelity (×1) | 3 | 2 |
| Capacity-1 correctness (×1) | 3 | 2 |
| Reproducibility (×1) | 3 | 3 |
| Cost in 45 min (×1) | 3 | 1 |
| Reviewability (×1.5) | 4.5 | 1.5 |
| Behavioural survival (×1) | 3 | 3 |
| **Weighted total** | **19.5** | **12.5** |

Winner unchanged: **u1**. Phase 08 implementation locks to u1.
