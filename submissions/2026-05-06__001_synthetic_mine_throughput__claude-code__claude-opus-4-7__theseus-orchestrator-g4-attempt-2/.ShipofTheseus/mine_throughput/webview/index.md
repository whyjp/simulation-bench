---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "12-theseus-view + 13-interactive-viewer (text mode)"
fingerprint: "webview-g4-attempt2-v1"
prev_fingerprint: "quality-gate-g4-attempt2-v1"
created_at: "2026-05-06T00:16:00Z"
grade: G4
---

# Webview index (8 tabs, text-mode under 45-min budget)

Per the budget-saturation-loop convention, the interactive HTML webview is
recorded as a markdown surrogate index with 8 tabs. Each tab points to the
underlying canonical artefact.

| Tab | Title | Source artefact |
| --- | --- | --- |
| 1 | Naming + timing | `naming/00-naming.md` + `timing/start.json` |
| 2 | Intent + refresh | `intent/01-intent.md` + `intent/01-{1..4}-intent.md` + `intent/01-{1..4}-intent.v2.md` + `intent/01-additional.md` |
| 3 | Interview + autonomy | `intent/04-{questions,answers,autonomy,stack,verification,runtime-prereq,refreshed}.md` |
| 4 | Critique | `intent/05-decisions.md` + `intent/05-refreshed.md` |
| 5 | Plan multiverse | `plan/06-plan.md` + `plan/candidates/universe-{1..4}/{meta,06-plan,07-cold-read}.md` + `plan/tournament-{01,02}.md` + `plan/dacapo-{rerun-01,flow}.md` + `plan/shadow-grade-01.json` + `plan/07-plan-review.md` |
| 6 | Implementation | `impl/08-impl-log.md` + `impl/candidates/universe-{1..4}/08-impl-log.md` + `impl/{tournament-impl-01,dacapo-rerun-impl-01,dacapo-flow,shadow-grade-impl-01}.{md,json}` + the actual code at `code/mine/*.py` |
| 7 | Quality + sprints | `quality/09-quality-gate.md` + `sprints/0{1,2,3}/{inputs,report}.json` |
| 8 | Handoff + decisions | `handoff/14-handoff.md` |
