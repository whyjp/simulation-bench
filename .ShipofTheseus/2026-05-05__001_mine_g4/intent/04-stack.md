---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.21
phase: 04-stack
fingerprint: stack-2026-05-05-001-mine-g4
prev_fingerprint: autonomy-2026-05-05-001-mine-g4
created_at: 2026-05-05T00:00:00Z
grade: G4
---

# 04 — Stack Lock

Runtime: Python 3.11+.

| Library | Purpose |
|---|---|
| `simpy` | Discrete event simulation engine. |
| `numpy` | RNG, statistics. |
| `pandas` | CSV / aggregation. |
| `pyyaml` | Scenario YAML loading. |
| (stdlib) `csv`, `json`, `pathlib`, `heapq`, `argparse`, `dataclasses`, `statistics`, `math` | Plumbing, Dijkstra, schemas. |

No GPU / no network / no plotting at runtime. Optional `matplotlib` is **not** in the run path.
