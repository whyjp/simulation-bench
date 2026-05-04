---
skill_name: theseus-orchestrator
skill_version: 0.9.15
phase: 04-runtime-prereq
fingerprint: sha256:rt04-v0915-cold01
prev_fingerprint: sha256:vf04-v0915-cold01
created_at: 2026-05-04T11:17:45Z
---

# Phase 04 — Runtime prerequisites

## Environment

- OS: Windows 11 (developer host)
- Shell: PowerShell or git-bash; `python` resolves via the repo `.venv`
- Python: 3.13 (matches v0914 metrics)
- Working directory: `D:\github\simulation-bench`

## Pre-existing repo dependencies (already installed)

`simpy`, `numpy`, `pandas`, `scipy`, `networkx`, `pyyaml`, `pytest` — confirmed via `requirements.txt` at repo root.

## Submission-local dependencies

`requirements.txt` mirrors the above so the submission folder is portable.

## Network

No network calls expected. The benchmark prompt explicitly forbids internet access. Only filesystem IO.

## Secrets

No secrets needed. Cold-mode run.

## Runtime budget

- Single replication target: < 100 ms
- Single scenario (30 reps) target: < 5 s
- Full sweep (6 scenarios × 30 reps) target: < 30 s; absolute hard cap 60 s
- Predecessor v0914 ran in 4.6 s; v0915 should be in the same ballpark.

## Observability

- stdout per scenario: `name: N reps, M events, mean t/h=X.X, elapsed=Y.Ys`
- Final stdout: `[run_experiment] done in T.Ts (R result rows, E event rows)`
- `outputs/event_log.csv` and `outputs/results.csv` survive the run for evaluator inspection.
