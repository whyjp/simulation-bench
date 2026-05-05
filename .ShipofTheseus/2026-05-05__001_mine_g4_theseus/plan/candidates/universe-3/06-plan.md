---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.22
phase: "06"
phase_name: plan
universe: 3
grade: G4
fingerprint: "P06-uni3-plan-2026-05-05-001-mine-g4"
prev_fingerprint: "P06-uni3-meta-2026-05-05-001-mine-g4"
created_at: "2026-05-05T00:10:30Z"
modules: 7
todo_count: 10
---

# Universe-3 plan — event-first, hand-coded paths, multiprocessing

## Differences vs universe-1 (≥20 line diff, semantic)

a- New `events.py` module hosts `Event` dataclass + `EventRecorder` — first-class.
b- `paths.py` replaces graph.py; hand-codes 4 canonical paths in a literal dict.
c- `simulation.py` uses `multiprocessing.Pool` to fan out replications.
d- ramp_closed scenario requires *re-coding* the bypass path (no automatic networkx reroute) — ASSUMPTION-violation risk for I5.
e- Event-emit calls are spread across `truck.py`, adding ~15 emit calls per cycle.

## Risk

i- ramp_closed scenario: hand-coded paths must be replaced manually with bypass paths. If we miss any, I5 fails. **High risk in 45-min budget.**
ii- multiprocessing on Windows requires `if __name__ == "__main__":` guard + pickle-friendly objects. SimPy `Environment` may not pickle. **Show-stopper risk.**

## Verdict

Universe-3 risk-loaded; suitable for >2h budget, not 45 min.
