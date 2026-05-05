---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.22
phase: "04"
phase_name: runtime-prereq
grade: G4
fingerprint: "P04-runtime-prereq-2026-05-05-001-mine-g4"
prev_fingerprint: "P04-verification-2026-05-05-001-mine-g4"
created_at: "2026-05-05T00:05:30Z"
---

# Phase 04 — Runtime prerequisites

| Need | Status | Action |
| ---- | ------ | ------ |
| Python 3.10+ | assumed already on machine | call `python --version` once during phase 08 sub-α |
| simpy | assumed pre-installed (prompt §Constraints) | import-test in phase 08 sub-α |
| networkx | assumed pre-installed | import-test |
| numpy + scipy + pandas + pyyaml | assumed pre-installed | import-test |
| matplotlib | optional (only if topology.png budget left) | import-test, swallow ImportError |
| simulation-bench repo on disk | yes (cwd D:\github\simulation-bench) | `git status` already shows clean |

## Secrets / data-egress check

a- No API keys involved — full offline run.
b- No PII in inputs (CSVs are synthetic mine topology).
c- No outbound HTTP — banned by Q-D1.
d- Output goes only to `submissions/<folder>/` on local disk + git branch.

→ no security-guard interrupt expected.
