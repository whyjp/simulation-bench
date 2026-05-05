---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.21
phase: 06-universe-1
fingerprint: u1-2026-05-05-001-mine-g4
prev_fingerprint: tournament-2026-05-05-001-mine-g4
created_at: 2026-05-05T00:00:00Z
universe_id: 1
seed_paradigm: spreadsheet-adjacent
score: 0.610
---

# Universe 1 — table-based, single-file, no CIs

Pre-computes shortest paths once. Dispatches each truck to its nearest loader, deterministically. Implicit ramp constraint via reduced effective speed. Single mean output.

```python
def cycle_time(truck): ...  # static
```

Rejected because: (a) `ramp_closed` rerouting is awkward, (b) saturation behaviour weak without explicit ramp `Resource(1)`.
