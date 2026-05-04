---
skill_name: theseus-orchestrator
skill_version: 0.9.15
phase: 04-stack
fingerprint: sha256:st04-v0915-cold01
prev_fingerprint: sha256:au04-v0915-cold01
created_at: 2026-05-04T11:17:15Z
---

# Phase 04 — Stack

## Language

Python 3.13 (matches repo `.venv` and predecessor `submission.yaml`).

## Direct dependencies (pinned soft)

| Package | Why | Pin |
| --- | --- | --- |
| simpy | DES kernel | >=4.0 |
| numpy | RNG, vector ops | >=1.26 |
| pandas | CSV / dataframe IO | >=2.1 |
| scipy | Student-t critical value | >=1.11 |
| networkx | shortest-path Dijkstra | >=3.2 |
| pyyaml | scenario YAML loader | >=6.0 |
| pytest | tests | >=8.0 |

(matplotlib intentionally omitted — no animation produced.)

## Layout

```
submissions/<taxonomy>/
├── README.md
├── conceptual_model.md       (also mirrored under outputs/)
├── requirements.txt
├── run_experiment.py         CLI entry point
├── data/                     (copy of benchmark data so the submission is self-contained)
├── mine_sim/
│   ├── __init__.py
│   ├── topology.py
│   ├── scenario.py
│   ├── resources.py
│   ├── entities.py
│   ├── experiment.py
│   ├── analysis.py
│   └── event_log.py
├── tests/
│   ├── __init__.py
│   ├── test_topology.py
│   ├── test_conservation.py
│   ├── test_repro.py
│   ├── test_analytical.py
│   └── test_schema.py            (NEW vs v0914)
├── outputs/                  (results.csv, summary.json, event_log.csv, conceptual_model.md, README.md)
├── results/evaluation_report.json
├── submission.yaml
├── run_metrics.json
├── token_usage.json
└── TRACE_POINTER.md
```
