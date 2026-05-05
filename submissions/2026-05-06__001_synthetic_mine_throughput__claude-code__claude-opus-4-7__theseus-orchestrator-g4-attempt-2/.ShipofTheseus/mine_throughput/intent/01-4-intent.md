---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "01-4-intent (refresh-1 sub-4: deliverable contract)"
fingerprint: "intent-r1-4-g4-attempt2-v1"
prev_fingerprint: "intent-r1-3-g4-attempt2-v1"
created_at: "2026-05-06T00:06:45Z"
grade: G4
---

# Refresh-1.4 — Deliverable contract

The submission folder shipped to evaluator must contain:

```
<submission_root>/
├── README.md                    (top-level submission README — points to outputs/)
├── conceptual_model.md          (top-level reading copy)
├── run_experiment.py            (entry point — runs all scenarios + writes outputs/)
├── requirements.txt
├── code/
│   └── mine/
│       ├── __init__.py
│       ├── topology.py
│       ├── scenarios.py
│       ├── routing.py
│       ├── sim.py
│       └── experiment.py
└── outputs/
    ├── conceptual_model.md       (canonical evaluator copy)
    ├── README.md                  (canonical evaluator copy)
    ├── results.csv
    ├── summary.json
    └── event_log.csv
```

`outputs/` is what `harness/evaluate_submission.py --outputs-dir` checks.
The top-level conceptual_model.md and README.md may be symlinks or copies of
the canonical files in `outputs/`. We will write the canonical files in
`outputs/` and copy them up to top-level for human readers.

`run_metrics.json` and `results/evaluation_report.json` are produced by the
harness during scoring, not by the agent.
