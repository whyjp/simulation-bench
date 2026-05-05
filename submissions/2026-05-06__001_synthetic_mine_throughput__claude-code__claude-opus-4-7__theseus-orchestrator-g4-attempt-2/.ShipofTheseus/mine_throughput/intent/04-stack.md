---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "04-stack"
fingerprint: "stack-g4-attempt2-v1"
prev_fingerprint: "autonomy-g4-attempt2-v1"
created_at: "2026-05-06T00:05:00Z"
grade: G4
---

# Phase 04 — Stack

| Layer | Choice | Rationale |
| --- | --- | --- |
| Language | Python 3.11+ | Prompt + repo evidence (`__pycache__/*.cpython-313`). |
| DES engine | `simpy` (latest 4.x) | Mandated by prompt. |
| Numerics | `numpy` | Stochastic samplers + summary stats. |
| Tabular IO | `pandas` | results.csv + event_log.csv. |
| Topology | `networkx` | Dijkstra shortest-path on directed graph. |
| Config | `pyyaml` | Scenario YAML loading. |
| Statistics | hand-rolled t-CI (df=29 → t≈2.045) | Avoids scipy dependency. |
| Tests | `pytest` (uses repo-provided `public_tests/`) | Schema invariants only. |
| No additions | scipy / matplotlib / pillow | Skip for 45-min budget; no animation / plot. |

`requirements.txt` will pin only `simpy>=4.0`, `numpy>=1.26`, `pandas>=2.0`,
`networkx>=3.1`, `pyyaml>=6.0`. No upper bounds (allows local cached wheels).
