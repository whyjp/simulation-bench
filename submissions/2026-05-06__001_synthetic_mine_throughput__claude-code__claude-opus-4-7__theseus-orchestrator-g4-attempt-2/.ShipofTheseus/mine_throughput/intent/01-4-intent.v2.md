---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "01-4-intent.v2 (refresh-2)"
fingerprint: "intent-r2-4-g4-attempt2-v1"
prev_fingerprint: "intent-r2-3-g4-attempt2-v1"
created_at: "2026-05-06T00:08:45Z"
grade: G4
---

# Refresh-2.4 — Deliverable contract (locked)

Same as refresh-1.4 with one addition: `code/mine/__init__.py` must be empty (so `import mine.sim` etc. resolves cleanly), and the submission's `run_experiment.py` adjusts `sys.path` to add `code/` so that `from mine.experiment import run_all` works regardless of cwd at invocation.
