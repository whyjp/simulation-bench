---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.22
phase: "04"
phase_name: stack
grade: G4
fingerprint: "P04-stack-2026-05-05-001-mine-g4"
prev_fingerprint: "P04-autonomy-2026-05-05-001-mine-g4"
created_at: "2026-05-05T00:05:00Z"
stack_locked: true
---

# Phase 04 — Stack lock

| Layer | Choice | Why |
| ----- | ------ | --- |
| Language | Python 3.10+ | prompt mandates Python |
| DES engine | `simpy` | prompt mandates SimPy |
| Graph | `networkx` | shortest-time routing on directed graph |
| Numerics | `numpy`, `scipy.stats` | t-CI95, distributions, RNG |
| I/O | stdlib `csv`, stdlib `json`, `pyyaml` | scenario YAMLs |
| Tabular | `pandas` | results.csv summarisation |
| Plot (optional) | `matplotlib` | topology.png if budget allows |
| Test runner | `unittest` (stdlib) | no extra dep, runs the invariant tests |

Frozen — phase 06 plan + phase 08 impl must reference exactly these.

## Banned

- Any networked install at runtime (no-internet)
- Any LLM-call inside the simulation
- Any pickled state crossing reps (each rep gets a fresh SimPy env)
