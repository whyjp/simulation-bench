---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.22
phase: "04"
phase_name: answers
grade: G4
fingerprint: "P04-answers-2026-05-05-001-mine-g4"
prev_fingerprint: "P04-questions-2026-05-05-001-mine-g4"
created_at: "2026-05-05T00:04:30Z"
answer_count: 11
source: "user invocation prompt (pre-baked, 0-intervention)"
---

# Phase 04 — Answers (mapped from user prompt)

| Q-ID | Answer | Source quote |
| ---- | ------ | ------------ |
| Q-G1 | **G4** (forced) | "g4 등급으로 강제해" |
| Q-D-AUDIENCE | **external-reviewer** | "별도 에이전트로 opus 를 이용해서 evaluate-submission skill … 제로 컨텍스트로 리뷰" |
| Q-D1 | **no internet** | "no-internet" |
| Q-D2 | **simpy + numpy + pandas + scipy + networkx + pyyaml + matplotlib** (per prompt §"Constraints") | prompt.md §Constraints |
| Q-D3 | `python harness/evaluate_submission.py …` + `python harness/measure_run.py …` | user prompt body |
| Q-D4 | **45 min wall-clock**, 0 user interventions | "45min / no-internet / 0-intervention prompt" |
| Q-D5 | G4 default 7 → fallback **3** with `fallback_reason: 45min budget cap` | budget-aware fallback per HARD-RULE 9.f |
| Q-D6 | shadow target = 95 (G4 default per HARD-RULE 9.h) — but here zero-context Opus grader produces actual rubric score, so we set internal `auto_pass ≥ 0.95` and let the external grader produce final score | bd grader-in-sprint defaults |
| Q-D7 | `submissions/2026-05-05__001_synthetic_mine_throughput__theseus-shipoftheseus__claude-opus-4-7__g4/` | folder taxonomy + branch already created |
| Q-D8 | `evaluate-submission` skill (separate Opus agent, zero context) — invoked via the Agent tool from this orchestrator session after outputs land | user prompt: "별도 에이전트로 opus 를 이용해서 evaluate-submission skill이 자동으로 위 8-step을 돌리고" |
| Q-D9 | self-cancel only if (i) budget exceeded by >10%, (ii) destructive operation needed, (iii) HARD-RULE 9 mandatory artefact unrecoverably corrupted | autonomy.md defaults |
