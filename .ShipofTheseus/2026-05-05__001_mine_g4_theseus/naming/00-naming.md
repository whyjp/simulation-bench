---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.22
phase: "00"
phase_name: naming
grade: G4
fingerprint: "P00-naming-2026-05-05-001-mine-g4"
prev_fingerprint: "(genesis)"
created_at: "2026-05-05T00:00:00Z"
---

# Phase 00 — Project Naming

## Project key

`2026-05-05__001_mine_g4_theseus`

(used as the directory under `.ShipofTheseus/` for all orchestrator artefacts)

## Submission taxonomy (target deliverable)

The simulation-bench submission registry uses the schema:

```
date__benchmark__harness__model[__run_tag]
```

Filled for this run:

| Slot | Value |
| ---- | ----- |
| date | `2026-05-05` |
| benchmark | `001_synthetic_mine_throughput` |
| harness | `theseus-shipoftheseus` |
| model | `claude-opus-4-7` |
| run_tag | `g4` |

→ submission folder name:
`2026-05-05__001_synthetic_mine_throughput__theseus-shipoftheseus__claude-opus-4-7__g4`

→ git branch:
`submission/2026-05-05__001_synthetic_mine_throughput__theseus-shipoftheseus__claude-opus-4-7__g4`

(branch already created + checked out — verified by `git rev-parse --abbrev-ref HEAD`).

## Scope of names this phase locks

a- `.ShipofTheseus/<project>/` directory — `2026-05-05__001_mine_g4_theseus`.
b- Submission folder under `submissions/` — full taxonomy above.
c- Git branch — `submission/...` prefix to mark it as a benchmark-submission branch (matches no submissions are merged to main convention; benchmark submissions live on long-lived branches per taxonomy).
d- Internal Python module name (locked tentatively, may refine in phase 06): `mine_sim`.

## Why phase 00 even at G4

G3+ matrix activates phase 00 — the project name fixes (a) directory keys for orchestrator artefacts, (b) branch + submission folder names that the evaluator harness will reference, and (c) module identity for downstream code. Locking it now prevents rename churn in phases 06/08.

## Linkage to upstream

This phase has no upstream artefact (genesis). Its fingerprint feeds into phase 01 (`intent/01-intent.md.prev_fingerprint = P00-naming-2026-05-05-001-mine-g4`).
