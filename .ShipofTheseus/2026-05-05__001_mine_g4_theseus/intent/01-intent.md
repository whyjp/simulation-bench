---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.22
phase: "01"
phase_name: intent
grade: G4
fingerprint: "P01-intent-2026-05-05-001-mine-g4"
prev_fingerprint: "P00-naming-2026-05-05-001-mine-g4"
created_at: "2026-05-05T00:01:00Z"
mindmap_quality_grade: A
mindmap_node_count: 28
mindmap_axes: ["entities", "resources", "events", "outputs"]
conceptual_completeness_grade: A
conceptual_d1_entity_count: 6
conceptual_d4_invariant_count: 5
---

# Phase 01 — Intent

## §a Headline

Build a Python+SimPy discrete-event simulation of an open-pit mine truck-haulage system over an 8-hour shift, run six required scenarios + ≥30 replications each + 95% CIs, write conceptual_model.md / results.csv / summary.json / event_log.csv / README.md to the submission's `outputs/` folder, and answer the six operational decision questions.

## §b Inputs (data/)

- `nodes.csv` — 14 nodes (parking, junctions, loaders LOAD_N/LOAD_S, crusher CRUSH, waste WASTE, maintenance MAINT)
- `edges.csv` — 34 directed edges; ramp E03 (capacity=1, max_speed_kph=18 up / 22 down) is the documented bottleneck; bypass E15-E17 is the alternate route
- `trucks.csv` — 12 truck records, payload 100 t, empty/loaded speed factors 1.00 / 0.85
- `loaders.csv` — L_N (slow 6.5±1.2 min, near at LOAD_N), L_S (fast 4.5±1.0 min, far at LOAD_S)
- `dump_points.csv` — D_CRUSH (3.5±0.8 min), D_WASTE (4.0±0.8 min, optional)
- `data/scenarios/*.yaml` — baseline + 5 sensitivities (trucks_4, trucks_12, ramp_upgrade, crusher_slowdown, ramp_closed)

## §c Outputs (submissions/<folder>/outputs/)

| File | Schema source |
| ---- | ------------- |
| `conceptual_model.md` | prompt §"Conceptual model design" |
| `results.csv` | prompt §"results.csv" — scenario_id, replication, random_seed, total_tonnes_delivered, tonnes_per_hour, ... |
| `summary.json` | prompt §"summary.json" — schema with means + ci95 per scenario + key_assumptions + bottlenecks |
| `event_log.csv` | prompt §"event_log.csv" — time_min, replication, scenario_id, truck_id, event_type, ... |
| `README.md` | prompt §"README.md" — 11 sections |

## §d Operational decision questions

1. Expected ore throughput in baseline 8-hour shift?
2. Likely bottlenecks?
3. Does adding more trucks materially help, or saturate?
4. Would improving the narrow ramp materially help?
5. Sensitivity to crusher service time?
6. Operational impact of losing main ramp?

## §e Required modelling discipline

Genuine SimPy DES — trucks active entities; loaders/crusher/capacity-1 edges as resources; topology drives routes + travel times; stochastic loading/dumping/travel; ≥30 reps; reproducible via base_random_seed (12345); fail clearly if a route is impossible.

## §f Likely bottleneck a priori

Edge E03 (ramp, capacity=1) is described as "intended transport bottleneck". With capacity=1 in *both* directions, it serializes uphill and downhill traffic separately. Crusher CRUSH (capacity=1, dump 3.5 min) is the second candidate. Saturation should appear between 8 and 12 trucks because the ramp+crusher already pin throughput.

## §g §m Domain model completeness (HARD-RULE 9.v / bs)

### §m.D1 — Entity catalog (≥5)

| Entity | Cardinality | Carries | Lifecycle |
| ------ | ----------- | ------- | --------- |
| Truck | 4–12 | empty/loaded flag, payload tonnes, current node, next edge | dispatch → travel-empty → load → travel-loaded → dump → repeat until shift end |
| Loader | 2 (L_N, L_S) | service-time distribution, queue | idle ↔ busy |
| Crusher | 1 (D_CRUSH) | service-time distribution, queue | idle ↔ busy |
| WasteDump | 1 (D_WASTE) | service-time distribution | idle ↔ busy (unused in baseline scenarios) |
| Edge (capacity-1) | E03_UP, E03_DOWN, E05_TO_CRUSH, E05_FROM_CRUSH, E07*, E09* | capacity slot | free ↔ occupied |
| MineGraph | 1 | nodes + edges + closure flags | static during run |

### §m.D2 — State space (each entity ≥2 states)

- Truck ∈ {at_park, traveling_empty, queued_at_loader, loading, traveling_loaded, queued_at_crusher, dumping, returning}
- Loader ∈ {idle, busy}
- Crusher ∈ {idle, busy}
- Edge ∈ {free, occupied (capacity reached)}
- Shift ∈ {warmup, active, ended}

### §m.D3 — Mermaid stateDiagram-v2

```mermaid
stateDiagram-v2
  [*] --> at_park
  at_park --> traveling_empty: dispatch
  traveling_empty --> queued_at_loader: arrive_at_loader
  queued_at_loader --> loading: loader_acquired
  loading --> traveling_loaded: load_complete
  traveling_loaded --> queued_at_crusher: arrive_at_crusher
  queued_at_crusher --> dumping: crusher_acquired
  dumping --> returning: dump_complete
  returning --> traveling_empty: re-dispatch (shift active)
  returning --> [*]: shift_ended
```

### §m.D4 — Domain invariants (≥3)

| ID | Invariant | Enforcement |
| -- | --------- | ----------- |
| I1 | Mass conservation: tonnes recorded at crusher == Σ payload of completed dump events for that scenario+rep | accumulator inside dump callback |
| I2 | Resource exclusivity: capacity-1 edge / loader / crusher never simultaneously held by two trucks | SimPy `Resource(capacity=1)` semantics + assert `len(users) ≤ capacity` |
| I3 | Monotonic time: SimPy now() never decreases; event_log ordered by time_min | SimPy guarantees + post-run sort check |
| I4 | Bounded queue: queue length per resource ≤ truck_count | post-run check on event_log |
| I5 | No deadlock: ramp_closed scenario must reroute via bypass, not stall infinitely; dispatcher fails loudly if no path | networkx shortest-path with closed-edge filter; raise `RouteNotFound` |

### §m.D5 — System boundary

In: trucks, loaders, crusher, waste dump (declared but unused in required scenarios), capacity-constrained roads (E03 ramp, E05 crusher approach, E07/E09 pit roads), shift = 8 h, single ore type (uniform 100 t payload).

Out: weather, breakdowns, shift changes, fuelling stops (MAINT node declared but optional and unused), driver fatigue, ore grade variability, pit-floor blasting cycles, mid-shift scenario changes.

## §h Mindmap (HARD-RULE 9.d — A grade default, 25+ nodes, 4 axes × ≥4 sub)

```mermaid
mindmap
  root((mine throughput sim))
    Entities
      Truck
        empty/loaded
        cycle counter
        current node
      Loader
        L_N slow near
        L_S fast far
      Crusher
        capacity 1
        service 3.5 min
      Edge (cap-1)
        E03 ramp
        E05 crusher approach
        E07/E09 pit roads
    Resources
      SimPy Resource cap=1
        loader.request
        crusher.request
        edge.request
      Edge contention
        ramp serialization
        bypass alternative
      Queue metrics
        queue_time_min
        queue_length
    Events
      truck dispatched
      arrive at loader
      load start/end
      arrive at crusher
      dump start/end
      return start
      shift end
      route invalid (raise)
    Outputs
      results.csv per rep
      summary.json per scenario
      event_log.csv full trace
      conceptual_model.md
      README.md narrative
```

(Total nodes ≈ 28; axes = 4 (Entities/Resources/Events/Outputs); each axis ≥ 4 sub; 3 axes have sub-sub-nodes — A grade default satisfied.)

## §i Linkage forward

Phase 02 (intent review) reads §a-§m and confirms scope is buildable in ≤ 45 min budget at G4 fan-out width fallback. Phase 04 interview answers are pre-baked from the user prompt (§j below) and locked into `intent/04-*.md`.

## §j Pre-baked phase-04 answers (mapped from user prompt)

| Q-ID | Question | User-supplied answer |
| ---- | -------- | -------------------- |
| Q-G1 | Grade selection | **G4** (forced) |
| Q-D1 | Internet | **none** (no-internet) |
| Q-D2 | Stack | **Python 3 + simpy + networkx + numpy + pandas + pyyaml** |
| Q-D3 | Audience | **external-reviewer** (graded by zero-context Opus subagent) |
| Q-D4 | Budget cap | **45 min wall, 0 user interventions allowed** |
| Q-D5 | Verification | **harness/evaluate_submission.py + harness/measure_run.py** |
| Q-D6 | Multiverse width | **G4 default 7, budget-aware fallback** |
| Q-D7 | Sprint cap | **trinity ≥2 per axis, total ≥6** |
| Q-D8 | Shadow grader | **zero-context Opus, evaluate-submission skill, after submission outputs land** |
| Q-D9 | Submission path | **submissions/2026-05-05__001_synthetic_mine_throughput__theseus-shipoftheseus__claude-opus-4-7__g4/** |
