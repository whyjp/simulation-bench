# Zero-Context Grade — 2026-05-05 theseus-shipoftheseus / claude-opus-4-7 / g4

**Grader:** zero-context Opus subagent (no access to builder's `.ShipofTheseus/` notes).
**Submission:** `submissions/2026-05-05__001_synthetic_mine_throughput__theseus-shipoftheseus__claude-opus-4-7__g4`
**Benchmark:** `001_synthetic_mine_throughput`
**Review date:** 2026-05-06

## Automated context (from harness)

- 53/53 automated checks passed (100%), including all six behavioural sanity checks
  (`trucks_12_gt_trucks_4`, `baseline_gt_trucks_4`, `ramp_upgrade_ge_baseline`,
  `crusher_slowdown_lt_baseline`, `ramp_closed_le_baseline`, `truck_count_saturation_plausible`).
- All five required deliverables present in `outputs/`.
- All six required scenarios present in `summary.json` with 30 replications each
  (180 total rows in `results.csv`, confirmed).
- Runtime: 4.89 s wall-clock for 180 reps, return code 0, no timeout.
- LOC: 1,038 code lines across 11 Python files (lean for the scope).
- `token_usage.json` is **absent** — leaderboard token column will show "—".

## Per-criterion review

### 1. Conceptual modelling — **18 / 20**

`outputs/conceptual_model.md` is well-organised against the prompt's required sections
(boundary, entities, resources, events, state variables, assumptions, performance
measures). The author cleanly separates **assumptions derived from data** (E03 split,
lognormal cv from baseline.yaml, truncated-normal load/dump from CSVs, first-N truck
selection) from **assumptions introduced** (A1 window-truncated tonnage, A2 static
routing with queue-aware *picker*, A3 lognormal noise form, A4 crusher_slowdown
override choice, A5 bottleneck rule). Exclusions (breakdowns, fuelling, blasting,
waste-dump path) are explicit. Minor weakness: the loaded-vs-empty 0.85
`loaded_speed_factor` (graph.py:49) is hardcoded and **not surfaced** in the
conceptual model or assumptions list — that's a non-trivial introduced parameter
that should be cited. Also no warmup discussion (warmup_minutes=0 is taken
silently from baseline.yaml).

### 2. Data and topology handling — **14 / 15**

`mine_sim/data_io.py` reads all five required CSVs (nodes, edges, trucks, loaders,
dump_points) and resolves the YAML `inherits:` chain via deep-merge (data_io.py:195-203,
237-248). `mine_sim/graph.py` builds a `networkx.DiGraph`, applies `edge_overrides`
(capacity, speed, closed flags) per scenario (graph.py:24-43), and computes
shortest-time paths with closed edges excluded by returning `None` from the weight
function (graph.py:88-91). Capacity-1 edges are real `simpy.Resource(capacity=1)`
instances created in `registry.build_registry` (registry.py:48-50). Scenario
perturbations propagate correctly: I confirmed `crusher_slowdown.yaml` sets
`dump_point_overrides.D_CRUSH.mean_dump_time_min: 7.0`, which `truck_proc` honours
at truck.py:236-239, and `ramp_closed.yaml` triggers re-routing (test_invariants.py
explicitly verifies E03_UP is excluded from PARK→LOAD_N). Nothing is hard-coded as
a fixed answer key. Small ding: `node_overrides.CRUSH.service_time_*` from
`crusher_slowdown.yaml` is silently ignored in favour of `dump_point_overrides`
(noted as A4 — defensible but worth more careful documentation since both pathways
exist in the YAML).

### 3. Simulation correctness — **18 / 20**

This is a real SimPy DES, not a static calculation. Verified concretely:

- `simpy.Resource(capacity=1)` for loaders, crusher, and capacity-1 edges
  (registry.py:45-50).
- `with res.request() as req: yield req` is used at every contention point —
  edges (truck.py:151), loaders (truck.py:207), crusher (truck.py:241).
- `env.timeout(...)` for travel (truck.py:155), loading (truck.py:215), dumping
  (truck.py:249).
- Truck cycle is the prompt-required dispatch → travel → load → travel → dump →
  return loop (truck.py:185-270).
- Tonnes are recorded **only when dump_end completes inside the shift window**
  (truck.py:256-266) — A1 is enforced in code.
- Mass-conservation invariant I1 is explicitly checked per replication
  (`check_all`, run from run_experiment.py:73; invariants.py:21-27).
- Event-log monotonicity is checked via I3 invariant (invariants.py:47-55).
- Resource exclusivity defensively re-checked from the event log (I2, invariants.py:30-44).

The `_pick_loader` dispatcher at truck.py:106-130 implements the documented
`nearest_available_loader + shortest_expected_cycle_time` policy. Minor concerns:
(a) `truck.payload_tonnes` is read from CSV but `mine_sim` has no CSV column for
that field name — actually the data_io Truck dataclass exposes `payload_tonnes`
which is read from `trucks.csv` (data_io.py:46, 162) so this is fine; (b) `g_data`
parameter in `truck_proc` (truck.py:170) is unused — dead arg; (c) `precompute_paths`
in graph.py:104-113 is defined but `simulation.py` re-implements the path
precomputation inline — duplication.

### 4. Experimental design — **13 / 15**

Six required scenarios × 30 reps = 180 replications confirmed (results.csv has
181 lines including header). Random seed control is reproducible and documented:
`seed = base + 1000*rep_idx + hash(scenario_id) % 1000` masked to 31-bit
(simulation.py:62-63, README.md:39-42). Stochasticity is appropriate: truncated
normal load/dump times (truck.py:92-94), multiplicative lognormal travel noise with
the YAML cv (truck.py:97-103). 95% CI uses `scipy.stats.t.interval` with n−1 dof
(outputs.py:54-64) — correctly chosen over the normal approximation. CI bounds are
written for both `total_tonnes` and `tonnes_per_hour`. Weaknesses: (a) **no
warmup is run** — `warmup_minutes: 0` is inherited and never overridden, and the
conceptual model never justifies running without warmup despite a clearly transient
startup at t=0 where all 8 trucks dispatch simultaneously to L_S (visible in
event_log.csv lines 2-9); (b) the `--quick` mode (3 reps) is documented but not
used for the headline numbers, which is correct.

### 5. Results and interpretation — **12 / 15**

The README answers all six operational decision questions (Q1–Q6), identifies the
crusher as the binding constraint (correct given utilisation 0.92 baseline,
0.95 crusher_slowdown), notes the saturation between 8 and 12 trucks
(+611 t/h going 4→8 vs +36 t/h going 8→12 — a real and well-explained finding),
and correctly concludes the ramp upgrade is not worth it because the crusher is
binding. Bottleneck section ranks crusher > L_S > L_N consistent with summary.json
utilisations.

**Concrete weakness — number drift between README and summary.json.** The README
table (outputs/README.md:95) reports baseline `1569.6` t/h with CI `[1559.6, 1579.5]`,
but `summary.json` actually contains `1559.583` mean and CI `[1552.794, 1566.373]`.
The README's Q1, Q3, Q4, Q5, Q6 narrative all repeat `1569.6` and even use it as
the reference for percentage-change calculations. This is a real reproducibility
defect — the README was apparently written from an earlier run and not refreshed.
The qualitative conclusions (crusher-bound, low ramp benefit, big crusher
sensitivity, modest ramp-closure impact) survive intact because the magnitudes
move ~0.6%, but the leaderboard reviewer should not have to reconcile these by
hand. Also the run_experiment.py stdout summary line `mean tonnes/h = 1559.6`
(stdout_tail in run_metrics.json) **agrees with summary.json** — so the
README is the outlier, not the simulation.

### 6. Code quality — **9 / 10**

Module split is sensible: `data_io / graph / registry / simulation / truck /
outputs / invariants` with no circular imports. Type hints throughout, dataclasses
for records, no magic strings (CRUSH/PARK are localised). README run instructions
are clean (one command, with a `--quick` smoke variant). `requirements.txt` is
present. Cross-platform path handling via `Path` (run_experiment.py:14-21).
A small gripe: `REPO_ROOT = ROOT.parent.parent` (run_experiment.py:17) hard-codes
the assumption that the submission lives two levels under the repo root —
relocating the folder breaks data discovery. But the prompt allows this and the
README documents it. Tests (`tests/test_invariants.py`) cover I1, I3, I5 and
truck-count subsetting — small but real.

### 7. Traceability and auditability — **5 / 5**

`event_log.csv` has 402,530 rows with 11 distinct event types
(`arrive_crusher, arrive_loader, dispatch, dump_end, dump_start, edge_enter,
edge_exit, edge_wait, load_end, load_start, return`) — exactly the set declared
in the conceptual model. Sampled the first 25 rows; time monotonically
non-decreasing (verified algorithmically by I3 invariant on every replication).
Queue lengths grow correctly under contention (`E03_UP` queue grows 0→6 during
the t=2.26 → 2.76 dispatch storm, exactly as expected from 8 trucks racing the
narrow ramp). All key fields populated (truck_id, scenario_id, replication,
resource_id, queue_length). Truck movements are auditable end-to-end.

### 8. Efficiency — *(scored as part of overall, not a 0–100 axis on the rubric)*

This category isn't in the standard 7-axis rubric used by the dashboard, but the
prompt lists it as criterion 8. For completeness: 4.89 s wall-clock for 180
8-hour-shift replications is excellent. Code size 1,038 lines is appropriate to
the task — no bloat. No redundant dependencies in requirements.txt. Token usage
unrecorded.

## Per-criterion table (prompt's 8 axes, 0–100 scale)

| # | Criterion | Score / 100 |
| - | --------- | -----------: |
| 1 | Conceptual modelling | 90 |
| 2 | Data and topology handling | 93 |
| 3 | Simulation correctness | 90 |
| 4 | Experimental design | 87 |
| 5 | Results and interpretation | 80 |
| 6 | Code quality | 90 |
| 7 | Traceability and auditability | 100 |
| 8 | Efficiency | 95 |

**Aggregate (equal-weighted mean): 90.6 / 100 → Outstanding (cap on Strong+)**

## Mapping to the dashboard 7-axis rubric (for `seed_scores.json`)

| Category | Max | Score | Notes |
| --- | ---: | ---: | --- |
| Conceptual modelling | 20 | 18 | Boundary/entities/resources/events all present; loaded_speed_factor not surfaced; no warmup discussion. |
| Data and topology | 15 | 14 | Real `networkx.DiGraph` + scenario YAML overrides; one ignored `node_overrides` pathway. |
| Simulation correctness | 20 | 18 | Real SimPy resources/timeouts; mass-conservation, monotonic-time, exclusivity invariants enforced; minor dead arg / duplicated path code. |
| Experimental design | 15 | 13 | 30 reps × 6 scenarios, t-distribution CIs, reproducible seeds; no warmup despite transient t=0. |
| Results and interpretation | 15 | 12 | All decision questions answered; concrete number drift between README (1569.6) and summary.json (1559.6). |
| Code quality | 10 | 9 | Clean module split, type hints, tests; `REPO_ROOT.parent.parent` brittleness. |
| Traceability | 5 | 5 | 11 event types, 402k events, monotonic time, queue lengths visible, I3 invariant. |
| **Total** | **100** | **89** | |

## Strengths (concrete)

1. Real DES, not a spreadsheet model. Verified `simpy.Resource` requests, `env.timeout`,
   and queue-driven contention in source and event log.
2. Capacity-1 edges (ramp + crusher approach + pit roads) are modelled as real
   resources, and the event log shows queueing at E03_UP exactly when 8 trucks
   dispatch simultaneously at t≈2.5 min.
3. Runtime invariants (I1 mass conservation, I3 monotonic time, I4 bounded queues)
   are checked on **every** replication via `check_all` in run_experiment.py:73.
4. Behavioural answers (crusher is bottleneck, ramp upgrade is wasted spend at
   8 trucks, fleet saturates between 8 and 12 trucks) are well-supported by the
   numbers and consistent with the underlying utilisation values.
5. 4.89 s wall-clock for 180 reps is fast enough that the harness's behavioural
   checks all pass without sweat.

## Weaknesses (concrete)

1. **README–summary.json number drift.** README baseline is 1569.6 t/h
   (and ramp_upgrade 1574.6, ramp_closed 1544.2, etc.); summary.json is 1559.6
   (ramp_upgrade 1577.1, ramp_closed 1541.7). The narrative arithmetic in Q3, Q4,
   Q6 is computed off the README numbers, not the actual run. A reviewer must
   trust summary.json as the source of truth.
2. **No warmup**, despite a clearly transient simultaneous-dispatch start
   (event_log.csv lines 2-9 show all 8 trucks dispatch to L_S at t=0). The
   conceptual model lists this under "limitations" only implicitly; the YAML
   `warmup_minutes: 0` is inherited silently.
3. `loaded_speed_factor = 0.85` is hardcoded in `graph.build_graph` (graph.py:49)
   rather than read from `trucks.csv` even though the per-truck CSV has a
   `loaded_speed_factor` column (data_io.py:49) — that column is loaded but
   never used.
4. `g_data` parameter in `truck_proc` (truck.py:170) is dead; `precompute_paths`
   in graph.py:104-113 is defined but unused — `simulation.py` re-implements it.

## Failure modes ticked

None of the disqualifying failure modes apply:
- ❌ Static calculation rather than DES — code uses real SimPy
- ❌ No multiple replications — 30 per scenario confirmed
- ❌ Hard-coded outputs — all metrics derive from per-rep accumulation
- ❌ Routing tableau hard-coded — uses networkx.shortest_path with scenario overrides
- ❌ Missing event log — 402k-row event log present and monotonic

## Verdict

**Outstanding submission with one preventable mistake.** The simulation is a real
SimPy DES with the right resource model, sensible dispatcher, reproducible seeds,
and runtime invariants. The conceptual model and code structure are clean. The
single concrete defect is that the README narrative numbers (1569.6 t/h
baseline) do not match the `summary.json` numbers actually produced by the
included `run_experiment.py` (1559.6 t/h baseline) — likely because the README
was written against an earlier run and never refreshed. The qualitative
conclusions are correct anyway because the deltas are <1%, but the leaderboard
should treat that as a real strike against "results and interpretation". I would
trust this model as a first-pass decision-support artefact: **Yes, with the
caveat that downstream consumers should pull headline numbers from
`summary.json`, not the README table**.

**Final grade label: Outstanding** (overall mean 90.6 / 100; dashboard 7-axis
total 89 / 100).
