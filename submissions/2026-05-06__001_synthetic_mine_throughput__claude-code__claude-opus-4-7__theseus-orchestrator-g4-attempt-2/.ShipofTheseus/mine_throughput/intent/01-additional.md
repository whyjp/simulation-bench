---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "01-additional (refresh-1)"
fingerprint: "intent-additional-g4-attempt2-v1"
prev_fingerprint: "intent-r1-4-g4-attempt2-v1"
created_at: "2026-05-06T00:07:00Z"
grade: G4
---

# Refresh-1.additional — Additional intent constraints

- The submission must be portable: a fresh clone of this branch, `cd` into
  the submission folder, `pip install -r requirements.txt`, then
  `python run_experiment.py` must produce the `outputs/` artefacts.
- The simulation runtime budget per scenario should be < 2 minutes on a
  modern laptop CPU; total < 12 minutes for all 6 scenarios × 30 reps.
- The event log will be written *streamingly* (`csv.DictWriter`) per
  replication-event to avoid memory bloat. Estimated size: ~50 events per
  replication × 30 reps × 6 scenarios ≈ 9000 events × ~12 columns × ~80
  bytes ≈ 8 MB raw, well under any practical limit.
- We will pre-compute shortest-path matrices once per scenario (after
  applying overrides) and reuse across replications — both for speed and to
  ensure routing identical across reps with identical scenario configuration.
