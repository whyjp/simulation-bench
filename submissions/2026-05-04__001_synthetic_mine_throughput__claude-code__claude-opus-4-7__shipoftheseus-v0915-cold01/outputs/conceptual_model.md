# Conceptual Model — Synthetic Mine Throughput (v0915)

## 1. Modelling purpose

Estimate ore throughput to the primary crusher over an 8-hour shift in a synthetic
open-pit mine and answer six operational decision questions:

1. Expected ore throughput at the crusher under the baseline 8-truck configuration?
2. Likely bottlenecks in the haulage system?
3. Does adding more trucks materially improve throughput, or does the system saturate?
4. Would improving the narrow ramp materially improve throughput?
5. How sensitive is throughput to crusher service time?
6. Operational impact of losing the main ramp route?

## 2. System boundary

| In scope | Out of scope |
|----------|--------------|
| Truck cycles: travel empty -> load -> travel loaded -> dump -> travel empty | Truck breakdowns, refuelling, shift changes |
| Loaders (LOAD_N, LOAD_S) as constrained resources | Operator skill variation, weather |
| Crusher (CRUSH) as constrained resource | Stockpile / blending / metallurgy |
| Capacity-bounded road segments (capacity <= 10 -> SimPy Resource) | Traffic-light / passing rules on wide haul roads |
| Routing on a directed graph derived from `edges.csv` | Tyre-wear, fuel consumption, emissions |
| Stochastic load / dump / travel times | Operator decision-making during the shift |
| Six required scenarios + two proposed scenarios | Maintenance bay (MAINT), waste haulage (WASTE) |

## 3. Entities

- **Truck** (active entity). Attributes: `truck_id`, `payload_tonnes` (100 t),
  `empty_speed_factor` (1.00), `loaded_speed_factor` (0.85), `start_node` (PARK).
  Each truck is one SimPy generator process.

The model does not separately track ore payloads — every truck carries the same
deterministic payload, so payload state collapses into the truck's `loaded /
empty` flag.

## 4. Resources

| Resource | SimPy capacity | Source |
|----------|---------------:|--------|
| Loader L_N | 1 | `loaders.csv` |
| Loader L_S | 1 | `loaders.csv` |
| Crusher CRUSH | 1 | `dump_points.csv` |
| Edge E03_UP / E03_DOWN (ramp) | 1 each | `edges.csv` capacity |
| Edge E05_TO_CRUSH / E05_FROM_CRUSH (crusher approach) | 1 each | `edges.csv` capacity |
| Edge E07_*, E09_* (single-lane pit roads) | 1 each | `edges.csv` capacity |
| Other haul / bypass roads (capacity 999) | unconstrained | `edges.csv` |

Edges with `capacity <= 10` are wrapped in `simpy.Resource`; capacity-999 edges
traverse without resource holds (queue-starvation noise eliminated).

## 5. Events

Per truck cycle, the recorder emits the following `event_type` values:

| Event | When |
|-------|------|
| `shift_start` | t=0, truck enters simulation |
| `dispatched_to_loader` | After loader selection, before travel |
| `edge_traversed` | After each road-segment traversal |
| `arrive_loader` | When truck reaches loader node |
| `load_start` | After acquiring loader resource |
| `load_end` | When loading completes (truck now loaded) |
| `arrive_crusher` | When truck reaches CRUSH node |
| `dump_start` | After acquiring crusher resource |
| `dump_end` | When dumping completes (**tonnes credited here**) |
| `shift_end` | At simulation end, per truck |
| `no_route_to_*` | Diagnostic if topology breaks (none observed in any scenario) |

## 6. State variables

- Truck location (current `node_id`)
- Truck `loaded` flag
- Loader queue length (`len(loader.queue)`)
- Crusher queue length (`len(crusher.queue)`)
- Loader busy time (cumulative)
- Crusher busy time (cumulative)
- Edge resource busy time per `edge_id` (cumulative)
- Per-truck cycle count, tonnes delivered, cycle times list
- Per-truck loader queue wait time, crusher queue wait time

## 7. Assumptions

### From the data
- Two loaders, single-bucket truck (one truck per loader at a time).
- Edge `capacity` field interpreted as max simultaneous trucks on that segment.
- `closed: true` removes the edge from the routing graph.
- Loaded trucks travel slower by `loaded_speed_factor` (0.85).
- All trucks start at PARK; return to PARK is **not** required (they cycle
  loader <-> crusher after first dispatch).

### Introduced
- Stochasticity: load and dump times follow a truncated normal clamped to
  [0.5 x mean, 2.0 x mean] (avoids negative or pathological draws).
- Travel-time noise: each edge traversal multiplies the deterministic time by
  `exp(N(0, sigma) - sigma^2/2)` (mean-preserving lognormal) with `sigma = 0.10`.
- Routing: shortest-time Dijkstra over the directed graph (edge weight =
  deterministic time at `max_speed_kph`, ignoring loaded factor and noise during
  path search; actual traversal time still respects them).
- Dispatching: nearest-available-loader by expected (path-time + queue-wait).
  Tie-break by shortest-expected-cycle-time. Recomputed each truck cycle so
  dispatch is dynamic.
- Truck process may complete an in-flight cycle up to 30 minutes past `shift_end`
  (drain), but never starts a new dispatch after `shift_end`.
- Tonnes credited only at `dump_end`. Partial cycles do not count.
- **v0915 differentiator** — multi-stream RNG: each replication's master seed is
  forked into three substreams (`load`, `dump`, `travel`) via
  `numpy.random.SeedSequence.spawn(3)` so changing one stochastic dial does not
  perturb the others. CRN-friendly for future paired comparisons.

### Limitations
- Truncated normal clamping is symmetric — extreme delays (>2 x mean) are not
  captured. For the configured CV (~0.18 for loaders, 0.23 for crusher) this is
  acceptable, but the model may under-estimate worst-case queue build-up.
- Edge resources are FIFO without preemption — reality may include passing on
  wide haul roads (we treat capacity = 999 as effectively unconstrained, so this
  matters only on capacity-1 segments where overtaking is genuinely impossible).
- No metallurgical or hopper buffer is modelled at the crusher — capacity is a
  single SimPy queue.
- Heterogeneous trucks would require duplicating the truck state machine; the
  input has homogeneous trucks so this is not exercised.

## 8. Performance measures

Per replication, `results.csv` records:

| Column | Definition |
|--------|------------|
| `total_tonnes_delivered` | Sigma payload over all `dump_end` events |
| `tonnes_per_hour` | total_tonnes / shift_length_hours |
| `average_truck_cycle_time_min` | mean of per-truck per-cycle elapsed times |
| `average_truck_utilisation` | mean of `min(busy_time / shift, 1)` per truck |
| `crusher_utilisation` | crusher_busy_time / shift |
| `loader_utilisation_L_N`, `loader_utilisation_L_S` | per-loader busy fraction |
| `average_loader_queue_time_min` | mean per-truck queue time before `load_start` |
| `average_crusher_queue_time_min` | mean per-truck queue time before `dump_start` |
| `total_cycles_completed` | Sigma cycles across trucks |
| `edge_utilisation_<edge_id>` | per-edge busy fraction (capacity-bounded edges only) |

Per scenario, `summary.json` records mean + 95 % CI Student-t (df = n-1) for
each metric, plus a top-5 bottleneck ranking that includes the crusher,
each loader, and every capacity-bounded edge.

## 9. Verification & validation strategy

- **Verification (does the model do what we intended)**:
  - `tests/test_topology.py` — graph build, ramp-closed reroute, ramp-upgrade speed
  - `tests/test_conservation.py` — tonnes only credited on `dump_end`; utilisations in [0,1]; tonnes/h <= crusher analytical bound
  - `tests/test_repro.py` — same seed -> identical totals; different seeds -> different totals
  - `tests/test_analytical.py` — simulated baseline ratio in [0.85, 1.00] of crusher-bound
  - `tests/test_schema.py` (new in v0915) — `summary.json` validates against the benchmark's `expected/summary_schema.json`

- **Validation (does the model represent reality plausibly)**:
  - Hand-computed analytical bounds for crusher (1714 t/h), loader pair (2256 t/h), ramp-direction (~18.9 trucks/h)
  - Comparing simulated bottlenecks to expected (crusher saturates at >=8 trucks;
    ramp is *not* binding at 8 trucks because crusher binds first)

## 10. Routing & dispatching logic

- **Routing (per scenario)**: directed graph from `edges.csv` minus closed edges
  and with `edge_overrides` applied. Shortest-time Dijkstra precomputed for the
  small set of (PARK / CRUSH / LOAD_N / LOAD_S) pairs; cached per scenario.
  Reachability is validated at scenario startup; missing routes raise a clear
  `RuntimeError` instead of silently producing zeros.
- **Dispatching (per truck cycle)**: nearest available loader by
  `expected (path_time + queue_wait)`; tie-break by shortest expected total cycle
  time. The expected queue wait uses `(in_use + queued) x mean_load_min`. The
  truck takes the cached path from current node to chosen loader, then from the
  loader node to CRUSH.

This makes dispatching dynamic: as loader queues grow, trucks rebalance toward
the less-busy loader. The routing graph itself is static within a scenario.

## 11. v0915 changes vs v0914

| Area | v0914 | v0915 |
|------|-------|-------|
| RNG | single Generator per replication | three substreams (`load`/`dump`/`travel`) via `SeedSequence.spawn(3)` |
| Reachability | implicit (silent if unreachable) | explicit `validate_reachability` gate at scenario start |
| `top_bottlenecks` | crusher + 2 loaders | crusher + 2 loaders + capacity-bounded edges (top-5) |
| Schema discipline | none | `summary.json` validates against benchmark `summary_schema.json`; nested CIs moved under `_stats` keys; flat schema-required keys are numbers |
| Tests | 4 files | 5 files (added `test_schema.py`) |
| Proposed scenarios | 1 (`trucks_10_ramp_upgrade`) | 2 (added `crusher_upgrade`) |

## 12. Recommendation confidence map (re: hallucination cost)

Each operational claim made in the README's Section 8 / 9 is tagged with an
evidence grade:

| Recommendation | Grade | Evidence |
|----------------|:-----:|----------|
| Crusher is the binding bottleneck at >= 8 trucks (Q2) | **A** | Analytical bound 1714 t/h; sim 1621.7 t/h (ratio 0.946). Direct measurement: crusher utilisation 0.94–0.998 in 5 / 6 scenarios. |
| 8 trucks is the saturation point (Q3) | **A** | Marginal tonnage from 8 -> 12 (+ 4.0 %) is < 1 / 9 of marginal from 4 -> 8 (+ 63.9 %); behavioural saturation check passes. |
| Ramp upgrade does not materially help at 8 trucks (Q4) | **A** | Sim difference + 0.4 % (ramp_upgrade 1627.5 vs baseline 1621.7), well within CI noise. |
| Crusher service rate is the dominant lever (Q5) | **A** | Halving crusher rate roughly halves throughput: 1621.7 -> 857.5 (- 47 %), matching the ratio of crusher service rates. |
| Losing the main ramp causes negligible throughput loss (Q6) | **B** | Sim shows + 0.13 % (statistical tie). The *direction* (<= 1.05 x baseline) is robust; the *magnitude* (~0 %) is sensitive to assumed travel-time noise. |
| Crusher approach (E05_TO_CRUSH) is the next-tier bottleneck after crusher / loaders | **B** | Direct measurement: edge utilisation 0.43 at baseline, 0.45 at trucks_12. Could become binding only with crusher upgrade. |
| Loaders are not at risk of becoming binding within the tested range | **B** | Loader utilisation 0.71-0.78 at baseline / 0.74-0.78 at trucks_12. Could shift to A with a wider sweep. |
| Proposed `trucks_10_ramp_upgrade` follow-up | **C** | Speculation. Not run in this submission. |
| Proposed `crusher_upgrade` follow-up | **C** | Speculation. Hypothesis: the binding constraint shifts to E05_TO_CRUSH or loaders once crusher mean drops to 2.5 min. |

**Reading guide.** Grade A claims are safe to act on with the documented
assumptions. Grade B claims are directionally safe but the magnitudes carry
model-assumption risk; treat as ranked priorities, not as commitments. Grade C
claims are *not* engineering recommendations — they are open questions or
acknowledged limitations.
