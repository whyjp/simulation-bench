---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.22
phase: "03"
phase_name: cold-read
grade: G4
fingerprint: "P03-cold-read-2026-05-05-001-mine-g4"
prev_fingerprint: "P02-intent-review-2026-05-05-001-mine-g4"
created_at: "2026-05-05T00:03:00Z"
reader_persona: "fresh simulation engineer with SimPy + networkx fluency, no prior context"
---

# Phase 03 — Cold Re-Read

A fresh reader (no exposure to phases 01-02) reads only `prompt.md` + `data/*.csv` + `data/scenarios/*.yaml` and writes their independent re-statement.

## Re-stated task (cold reader voice)

Build a SimPy haulage simulation. Trucks dispatch from PARK, drive to either LOAD_N or LOAD_S, load 100 t, drive back to CRUSH, dump, return. The interesting structural feature is edge E03 (the ramp): capacity 1, max_speed 18 kph uphill / 22 kph downhill, *both directions are the same physical thing modelled as two edges with shared capacity = 1 each direction*. Simulate 8 h × 30 reps × 6 scenarios. Report tonnes/h with 95% CIs. Identify bottleneck. Answer 6 decision questions.

## Reader's tensions / surprises

a- "the same physical constraint simplified as separate edges" — the prompt explicitly notes E03_UP and E03_DOWN are the *same* ramp simplified as two directed edges with capacity 1. Cold reader interprets this as: in `ramp_closed` we close both, in `ramp_upgrade` we upgrade both. We do NOT model them as a single shared lane (which would require a 2-direction lock); the data already simplified that.

b- Loader L_N is closer (less driving) but slower (6.5 min vs 4.5 min). Reader expects baseline to use both, with `nearest_available_loader` picking based on distance + load-time + queue.

c- The crusher has a small dump time (3.5 min) but capacity 1, so 8 trucks cycling at ~25 min each → ~17 dump/h ≈ 1700 t/h IF the ramp doesn't bind. Ramp at 950 m / 18 kph empty + 950 m / 22 kph loaded ≈ 3.2 + 2.6 = 5.8 min just for the ramp portion of one cycle, plus the rest of the haul road. Ramp serialization may push effective cycle to >40 min and push throughput lower.

d- Reader notices `E05_TO_CRUSH` is also capacity 1 — that's the crusher *approach road*, which means the crusher's natural in/out lane is also a serializing point.

e- Reader notices the truck table has 12 entries but baseline.yaml says `truck_count: 8`. So we read 12 from CSV but **only use the first N rows** per scenario.fleet.truck_count. Document this.

## Cold reader's predicted answers (sanity for later validation)

- Baseline tonnes/h: roughly 800-1500 t/h, depending on whether ramp or crusher binds
- Bottleneck: ramp E03 (likely) and/or crusher
- trucks_12 vs trucks_4: trucks_12 ≥ trucks_4 by a clear margin, but trucks_12 vs baseline (8) saturates (small marginal gain)
- ramp_upgrade: should improve throughput materially if ramp binds
- crusher_slowdown: should reduce throughput
- ramp_closed: forces all traffic through bypass (J2→J7→J8→J4); bypass is longer (~3500 m total vs ~2050 m), so throughput drops materially

## Concordance with phase 01

Cold reader agrees with phase 01 §m and §f. No blocking divergence. Phase 06 plan will incorporate point (a) (separate-edges-but-same-physical) into the conceptual_model.md note.
