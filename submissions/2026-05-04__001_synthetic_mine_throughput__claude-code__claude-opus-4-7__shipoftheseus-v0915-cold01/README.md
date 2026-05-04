# Synthetic Mine Throughput — SimPy Discrete-Event Simulation (v0915)

A reproducible discrete-event simulation of an open-pit mine ore-haulage system,
built on SimPy. Estimates ore throughput to the primary crusher across six
required scenarios over 30 replications each, and answers six operational
decision questions.

This is the **v0915** submission produced via the `theseus-orchestrator`
harness in autonomous mode. See Section 11 of `outputs/conceptual_model.md` for
the differences vs the v0914 submission.

## 1. Install dependencies

Tested on Python 3.13.

```bash
pip install -r requirements.txt
```

Required packages: `simpy`, `numpy`, `pandas`, `scipy`, `networkx`, `pyyaml`,
`jsonschema`, `pytest`.

## 2. Run the simulation

From the submission root:

```bash
# default — 6 scenarios x 30 replications, reads from ./data
python run_experiment.py

# subset of scenarios
python run_experiment.py --scenarios baseline,ramp_closed

# fewer replications (smoke test)
python run_experiment.py --replications 3

# explicit data and output dirs
python run_experiment.py --data-dir /path/to/data --out-dir /path/to/outputs
```

Outputs are written to `outputs/`:

- `outputs/results.csv` — one row per (scenario, replication) (180 rows)
- `outputs/summary.json` — per-scenario aggregates with 95 % CI Student-t
- `outputs/event_log.csv` — per-event truck trace (~285 000 rows)
- `outputs/conceptual_model.md` — full conceptual model design
- `outputs/README.md` — quick reference

End-to-end runtime on a developer laptop: **~5 seconds** for the full 6 x 30 sweep.

## 3. Reproduce

The reference run uses `base_random_seed = 12345` (from `data/scenarios/baseline.yaml`).
Per-(scenario, replication) seed is `12345 + 1000 * scenario_index + replication_index`,
so any scenario / replication can be re-run independently and reproduces
bit-for-bit. Within each replication, three independent substreams (load /
dump / travel) are forked via `numpy.random.SeedSequence.spawn(3)`.

```bash
python -m pytest tests/ -q
```

All five test files (`test_topology.py`, `test_conservation.py`, `test_repro.py`,
`test_analytical.py`, `test_schema.py`) must pass before the model is considered
ready.

## 4. Conceptual model

See `outputs/conceptual_model.md` for the full system boundary, entities,
resources, events, state variables, assumptions, performance measures, and
recommendation confidence map.

In short:

- Trucks are SimPy generator processes; loaders, crusher, and capacity-1 road
  segments are `simpy.Resource` instances.
- Routing is shortest-time Dijkstra on the directed graph rebuilt per scenario
  (closed edges removed; `edge_overrides` applied; reachability validated at
  scenario start).
- Dispatching: nearest-available-loader by expected (path-time + queue-wait),
  tie-break by shortest-expected-cycle.
- Tonnes are credited only on the `dump_end` event at the crusher.
- RNG: per-replication `SeedSequence.spawn(3)` -> `rng_load`, `rng_dump`,
  `rng_travel`.

## 5. Main assumptions

- Homogeneous trucks (100 t payload; empty 1.00 / loaded 0.85 speed factors).
- Loading and dumping times are truncated normals, clamped to [0.5 x mean, 2.0 x mean].
- Travel-time noise is mean-preserving lognormal with sigma =
  `travel_time_noise_cv` (default 0.10).
- Capacity-bounded edges with `capacity <= 10` are SimPy resources; high-capacity
  haul roads are unconstrained pass-through.
- 8-hour shift; trucks may complete an in-flight cycle up to 30 minutes past
  shift end (drain) but never start a new dispatch after shift end.
- Tonnes counted only at completed `dump_end`. Partial cycles do not count.

## 6. Routing & dispatching logic

- **Routing (per scenario)**: at scenario start, the directed graph is rebuilt
  with `closed: true` edges removed and `edge_overrides` applied. Reachability
  is validated for each (start_node, loader_node) and (loader_node, CRUSH)
  pair; failures raise a clear `RuntimeError`. Shortest-time Dijkstra is
  precomputed for the (PARK / CRUSH) <-> (LOAD_N / LOAD_S) pairs and cached.
- **Dispatching (per truck cycle)**: each truck, on entering its cycle, picks
  the loader minimising `expected (path_time + queue_wait_estimate)`. Queue
  wait is estimated as `(in_use + queued) x mean_load_min`. Ties are broken by
  shortest expected total cycle time. Dispatch is dynamic — trucks rebalance as
  loader queues grow.
- If a route is impossible (e.g. catastrophic topology change), the truck logs
  `no_route_to_loader` / `no_route_to_crusher` and exits the loop. None of the
  six required scenarios trigger this.

## 7. Key results (6 scenarios x 30 replications, 8-hour shift)

All values are means with 95 % CI Student-t (df = 29). Full CI bounds are in
`outputs/summary.json`.

| Scenario | Total tonnes | t/h | Crusher util | L_N util | L_S util | Mean cycle (min) | Crusher Q (min) | Loader Q (min) |
|----------|-------------:|----:|-------------:|---------:|---------:|-----------------:|----------------:|---------------:|
| `baseline` (8 trucks) | 12 973.3 | 1621.67 | 0.943 | 0.730 | 0.716 | 30.08 | 53.92 | 45.18 |
| `trucks_4` | 7 916.7 | 989.58 | 0.573 | 0.370 | 0.484 | 24.56 | 12.66 | 17.49 |
| `trucks_12` | 13 496.7 | 1687.08 | 0.989 | 0.775 | 0.749 | 43.47 | 168.73 | 47.99 |
| `ramp_upgrade` | 13 020.0 | 1627.50 | 0.943 | 0.731 | 0.720 | 29.98 | 54.36 | 45.85 |
| `crusher_slowdown` | 6 860.0 | 857.50 | 0.998 | 0.402 | 0.385 | 56.31 | 230.36 | 16.13 |
| `ramp_closed` | 12 990.0 | 1623.75 | 0.945 | 0.734 | 0.714 | 30.09 | 56.30 | 45.69 |

## 8. Answers to the operational decision questions

### Q1. Expected ore throughput at the baseline 8-truck shift?

**~12 973 t per shift** (95 % CI ~[12 906, 13 040]) — equivalently
**~1 622 t/h** (95 % CI ~[1 614, 1 630]). At 100 t per truck, this is ~130
truck cycles per shift, distributed roughly evenly across LOAD_N and LOAD_S.

### Q2. Likely bottlenecks?

The **primary crusher is the binding bottleneck** at the baseline 8-truck
configuration. Evidence:

- Crusher utilisation 0.943 — close to the analytical bound 1.0.
- Average crusher queue time 53.9 min/truck per shift.
- Loader utilisations are well below 1.0 (0.730 / 0.716) and loader queue time
  is smaller (~45 min) and partly an artefact of the dispatch policy.
- The narrow ramp (E03_UP / E03_DOWN, capacity 1) is **not** binding — see Q4.

The **second-tier bottleneck is the crusher approach edge** (`E05_TO_CRUSH`,
capacity 1) at utilisation 0.43 — the only capacity-1 edge close to the
crusher. The ramp itself ranks lower at ~0.20–0.25 utilisation under baseline.
This widening of the bottleneck list is a v0915 differentiator vs v0914.

### Q3. Does adding more trucks materially improve throughput?

**The system saturates around 8 trucks.** Going from 8 -> 12 trucks moves
throughput only from 1 622 -> 1 687 t/h (**+ 4.0 %**), while crusher utilisation
rises from 0.943 -> 0.989 and crusher queue time more than triples (54 -> 169
min). Going from 8 -> 4 trucks drops throughput to 990 t/h (**- 39 %**), because
the system is fleet-bound at low truck counts.

Recommendation: 8 trucks is the right operating point for the current crusher
service rate. Further trucks add queueing without throughput.

### Q4. Would improving the narrow ramp materially improve throughput?

**No — at 8 trucks the ramp is not binding.** `ramp_upgrade` (capacity 1 -> 999,
speed 18 -> 28 kph) yields 1 627.5 t/h vs the baseline's 1 621.7 t/h — within
noise (+ 0.4 %). The crusher is the binding constraint, so easing the ramp only
shortens the loaded leg time slightly and feeds the crusher's queue faster.

If a future scenario combined a faster crusher with more trucks, the ramp could
become binding — see proposed scenario `trucks_10_ramp_upgrade`.

### Q5. How sensitive is throughput to crusher service time?

**Very sensitive.** Increasing mean dump time from 3.5 -> 7.0 min in
`crusher_slowdown` cuts throughput from 1 622 -> 857 t/h (**- 47 %**), and crusher
utilisation rises to 0.998 (essentially saturated). Crusher queue time per
truck jumps to 230 min — every truck spends ~half its shift waiting at the
crusher.

This is the key sensitivity: **throughput is approximately linearly proportional
to crusher service rate** in the operating range that matters (loaders and
ramps stay sub-saturated).

### Q6. Operational impact of losing the main ramp?

**Surprisingly small at 8 trucks.** `ramp_closed` yields 1 623.8 t/h vs
baseline 1 621.7 (**+ 0.13 %**, statistical tie). The bypass route via
J1 -> J2 -> J7 -> J8 -> J4 has higher speed limits (24-30 kph vs the ramp's 18
kph) and unconstrained capacity, so the total cycle time barely moves.

This is a real operational insight: the ramp was *thought* to be a potential
choke, but at the current crusher service rate the bypass absorbs the diversion
without measurable throughput loss. The ramp matters only if (a) the crusher is
upgraded (lifting the binding constraint upward), or (b) more trucks are added
beyond 12.

## 9. Likely bottlenecks (ranked, baseline scenario)

1. **Primary crusher** — utilisation 0.943; saturates at 0.998 under
   `crusher_slowdown` and 0.989 at `trucks_12`.
2. **Loader L_N** — utilisation 0.730 at baseline; 0.775 at `trucks_12`.
3. **Loader L_S** — utilisation 0.716 at baseline; 0.749 at `trucks_12`.
4. **Edge E05_TO_CRUSH** (crusher approach, capacity 1) — utilisation 0.430 at
   baseline; the next-tier non-loader bottleneck.
5. **Edge E09_FROM_LOAD_S** (south pit single-lane return) — utilisation 0.372
   at baseline.

The narrow ramp E03 ranks below all of the above at baseline. It rises only
when the crusher is upgraded out of the binding position.

## 10. Limitations

- No truck breakdowns, refuelling, shift changes, or operator variability.
- Truncated normal stochasticity is symmetric (clamped to [0.5 x mean, 2.0 x mean]);
  extreme delays (>2 x mean) are not represented.
- Edge resources are FIFO without preemption — reality may include passing on
  wide haul roads, not relevant given capacity-999 modelling.
- The crusher is modelled as a single SimPy queue; no separate hopper buffer.
- Waste haulage is not modelled — none of the six scenarios direct trucks to the
  WASTE dump.
- Routing uses deterministic edge weights for path search; actual traversal
  applies stochastic noise. This is conservative (path choice does not reroute
  based on realised noise).

## 11. Suggested improvements / further scenarios

- **`trucks_10_ramp_upgrade`** (proposed): combine ramp upgrade with 10 trucks
  to isolate whether the ramp becomes binding before the crusher when the fleet
  grows.
- **`crusher_upgrade`** (proposed): reduce crusher mean to 2.5 min to confirm
  the binding constraint shifts away from the crusher and identify the next
  binding resource. Hypothesis from the v0915 bottleneck widening: the next
  binding resource is `E05_TO_CRUSH`.
- Add stochastic truck breakdowns (Poisson with mean MTBF) to test resilience
  against availability < 1.0.
- Model crusher as a 2-stage process (hopper buffer + crusher), allowing
  decoupled buffer absorption of arrival bursts.
- Replace the symmetric-clamped truncated normal with a lognormal for load /
  dump durations to capture tail delays.

## 12. File layout

```
submission_root/
├── README.md                  this file
├── requirements.txt
├── run_experiment.py          CLI entry point
├── data/                      copy of benchmark data (self-contained)
├── mine_sim/
│   ├── __init__.py
│   ├── topology.py            graph build, scenario overrides, edge time draws
│   ├── scenario.py            yaml loader + inheritance merge
│   ├── resources.py           SimPy Resource pool (loaders, crusher, edges)
│   ├── entities.py            truck process generator
│   ├── experiment.py          single-replication driver + multi-stream RNG
│   ├── analysis.py            CI95 student-t + bottleneck ranking
│   └── event_log.py           streaming event recorder
├── tests/
│   ├── test_topology.py
│   ├── test_conservation.py
│   ├── test_repro.py
│   ├── test_analytical.py
│   └── test_schema.py
└── outputs/
    ├── results.csv
    ├── summary.json
    ├── event_log.csv
    ├── conceptual_model.md
    └── README.md
```

## 13. Pointers and trace

- `TRACE_POINTER.md` — file inventory, reproduction commands, and the location
  of the 15-phase agentic trace at `.ShipofTheseus/synthetic_mine_throughput_v0915_cold01/`.
- `submission.yaml` — harness / model / run_tag / intervention metadata.
- `run_metrics.json` — wall clock + LOC, generated by upstream `harness/measure_run.py`.
- `token_usage.json` — Claude Code does not expose per-session token totals.
- `results/evaluation_report.json` — automated + behavioural check tally.
