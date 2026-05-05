---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.21
phase: 04-runtime-prereq
fingerprint: runtime-prereq-2026-05-05-001-mine-g4
prev_fingerprint: verification-2026-05-05-001-mine-g4
created_at: 2026-05-05T00:00:00Z
grade: G4
---

# 04 — Runtime Pre-requisites

- `python --version` ≥ 3.11
- `pip install simpy numpy pandas pyyaml` (already typically present in the bench environment)
- Run from repository root: `python submissions/.../run_experiment.py` or via `harness/measure_run.py`.
- No secrets, no network egress, no shell escalation.
