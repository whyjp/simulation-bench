---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.22
phase: "04"
phase_name: questions
grade: G4
fingerprint: "P04-questions-2026-05-05-001-mine-g4"
prev_fingerprint: "P03-cold-read-2026-05-05-001-mine-g4"
created_at: "2026-05-05T00:04:00Z"
question_count: 11
interview_mode: "pre-baked from user prompt"
---

# Phase 04 — Questions (the only legal interrupt)

Per the orchestrator HARD-RULE, this is the only place the orchestrator may interact with the user. The user has explicitly stated `0-intervention` and pre-baked the answers in the invocation prompt, so all questions are answered from that prompt — no live interrupt needed.

## Q-G1 — Grade

Q: G1 / G2 / G3 / G4 / G5?

## Q-D-AUDIENCE — commentary policy (HARD-RULE 9.k)

Q: code commentary audience? `internal-self` / `external-reviewer (default)` / `mixed`?

## Q-D1 — Internet allowed?

Q: may the implementer use internet during phases 06/08?

## Q-D2 — Stack

Q: which Python libs are pre-allowed (no install needed)?

## Q-D3 — Verification commands

Q: which commands does the user expect us to invoke for grading?

## Q-D4 — Budget

Q: what is the wall-clock cap?

## Q-D5 — Multiverse width

Q: G4 default fan-out width is 7. Budget-aware fallback allowed?

## Q-D6 — Sprint trinity / threshold

Q: target_score for shadow grader, and per-axis sprint count minimum?

## Q-D7 — Submission path

Q: where does the submission folder live?

## Q-D8 — Shadow grader location

Q: which agent runs the shadow grade and from where?

## Q-D9 — Cancel / abort

Q: under what conditions should the orchestrator self-cancel?
