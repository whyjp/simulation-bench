---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "06-plan (canonical)"
fingerprint: "plan-canonical-g4-attempt2-v1"
prev_fingerprint: "dacapo-flow-g4-attempt2-v1"
created_at: "2026-05-06T00:12:30Z"
grade: G4
universe: 1
---

# Phase 06 — Canonical plan (= universe-1 + Da Capo deltas)

The canonical plan is `plan/candidates/universe-1/06-plan.md`. Da Capo deltas
folded in:

1. **Queue length capture**: `len(loader_resource.queue)` is read inside the
   `truck_process` immediately *before* `loader_resource.request()` returns,
   to populate `queue_length` in event_log on `arrive_loader`/`arrive_crusher`.
2. **Dispatcher closed signature**: `pick_loader(loader_ids, loaders_busy_until, expected_path_time_min) -> loader_id`. No globals.
3. **Analytical sanity check in README**: report theoretical loader-bound and crusher-bound throughput, and compare to baseline mean as a cross-check.

All other content of universe-1 06-plan.md applies verbatim. See:
- `plan/candidates/universe-1/06-plan.md` (full body, 8 items including impl guidance)
- `plan/tournament-01.md` (4-way tournament)
- `plan/tournament-02.md` (re-run)
- `plan/dacapo-rerun-01.md` (cross-universe lessons)
- `plan/shadow-grade-01.json` (zero-context plan grade 24/24)
