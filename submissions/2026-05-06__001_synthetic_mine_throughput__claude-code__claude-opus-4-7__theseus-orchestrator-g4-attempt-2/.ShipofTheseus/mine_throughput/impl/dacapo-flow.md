---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "08-dacapo-flow"
fingerprint: "dacapo-flow-impl-g4-attempt2-v1"
prev_fingerprint: "dacapo-impl-01-g4-attempt2-v1"
created_at: "2026-05-06T00:14:50Z"
grade: G4
---

# Da Capo flow — Phase 08

```mermaid
sequenceDiagram
    participant impl as universe-1 implementation
    participant smoke as smoke (1 rep baseline)
    participant fix as bug-fix patch
    participant full as full run (6 scenarios × 30 reps)
    participant eval as harness/evaluate_submission
    impl->>smoke: python run_experiment.py --replications 1 --scenarios baseline
    smoke-->>impl: throughput sane, truck_util = 0.0 ❌
    impl->>fix: incremental accumulation in _traverse / truck_process
    fix->>smoke: re-smoke
    smoke-->>fix: truck_util = 0.764 ✓
    fix->>full: full run
    full-->>impl: 6 scenarios × 30 reps ; runtime 4 s
    impl->>eval: evaluate_submission.py
    eval-->>impl: 53/53 ✓
```

## Timeline

| t (rel) | Step | Artefact |
| --- | --- | --- |
| 0 | Universe-1 first impl | code/mine/{*.py}, run_experiment.py, requirements.txt |
| +1 | Smoke 1 rep baseline | (regression observed) |
| +2 | Bug fix (accumulator) | sim.py edits |
| +3 | Re-smoke | sane truck_util |
| +4 | Full 6×30 run | outputs/{results.csv, summary.json, event_log.csv} |
| +5 | Tournament + da-capo records | impl/{tournament,dacapo-*}.md |
| +6 | Public_tests + evaluate_submission | 53/53 |
