# Conceptual model — Synthetic mine throughput

## System boundary

**Included.** The eight-hour ore-haulage cycle of a synthetic open-pit mine
modelled as a directed graph of 15 nodes and (up to) 34 edges:

- two ore loading faces (`LOAD_N`, `LOAD_S`);
- one primary crusher (`CRUSH`);
- one truck parking node (`PARK`) where trucks are initially idle;
- six junctions (`J1`–`J8`) including the narrow main ramp `J2 ↔ J3`
  (`E03_UP/E03_DOWN`, capacity 1 per direction) and a longer western bypass
  `J2 → J7 → J8 → J4` that re-joins the haul network at the crusher junction;
- single-lane pit-access roads (`E07_*`, `E09_*`) and the crusher approach
  (`E05_*`), all of capacity 1 per direction.

**Excluded.** Maintenance / refuelling at `MAINT`, the waste dump `WASTE`,
truck-on-truck collisions / overtaking, fuel and tyre wear, weather, shift
changeovers, breakdowns. The prompt focuses on ore-to-crusher throughput; the
model deliberately stays narrow to keep the modelled mechanism interpretable.

## Entities

| Entity | Cardinality | Notes |
| --- | --- | --- |
| Truck | 4 / 8 / 12 (per scenario) | Active SimPy `Process`. Cycles loader → crusher indefinitely until shift end. |

Trucks are the only active entities. Ore is implicitly modelled as truck
payload state (`loaded ∈ {0, 1}` × per-loader bucket capacity in tonnes).

## Resources

| Resource | Cardinality | SimPy primitive |
| --- | --- | --- |
| Loader (`L_N`, `L_S`) | 2 | `Resource(capacity=1)` per loader. |
| Crusher (`D_CRUSH`) | 1 | `Resource(capacity=1)`. |
| Capacity-1 road segment | 8 in baseline | `Resource(capacity=1)` per directional edge with `capacity ≤ 1`: `E03_UP`, `E03_DOWN`, `E05_TO_CRUSH`, `E05_FROM_CRUSH`, `E07_TO_LOAD_N`, `E07_FROM_LOAD_N`, `E09_TO_LOAD_S`, `E09_FROM_LOAD_S`. |

Free-flow edges (`capacity ≥ 999`) are modelled as time-consuming events
without resource contention.

## Events

The model emits a closed enum of event types into `outputs/event_log.csv`:

| Event | Trigger |
| --- | --- |
| `dispatched` | Truck enters the simulation at `PARK` (t = 0). |
| `arrive_loader` | Truck reaches a loader node, before requesting the loader resource (queue length captured). |
| `loading_start` / `loading_end` | Loader resource granted / released. |
| `arrive_crusher` | Truck reaches `CRUSH`, before requesting the crusher resource. |
| `dump_start` / `dump_end` | Crusher resource granted / released. The throughput counter increments at `dump_end` if `time_min ≤ 480`. |
| `route_blocked` | No path exists from current location to the requested destination after applying scenario closures. The truck idles for the rest of the shift; the simulation does not crash. |

## State variables

Per-replication state held in the simulator object:

- `total_tonnes` (running sum, capped at `dump_end` events with `t ≤ 480`).
- `cycle_times` (list of `dispatch → next dispatch` durations).
- `truck_busy_time[truck_id]` (loading + dumping + travelling minutes).
- `crusher_busy_time` (cumulative).
- `loader_busy_time[loader_id]` (per loader).
- `edge_busy_time[edge_id]` (cumulative wall-time the capacity-1 lane was held).
- `loader_queue_waits[loader_id]` (per-event waits between `arrive_loader` and
  `loading_start`).
- `crusher_queue_waits` (waits between `arrive_crusher` and `dump_start`).
- `events` (full event log).

## Assumptions

### Derived from the data

- Loading-time mean and SD are taken from `loaders.csv` per loader
  (`L_N`: μ=6.5, σ=1.2; `L_S`: μ=4.5, σ=1.0).
- Dumping-time mean and SD are taken from `dump_points.csv`
  (`D_CRUSH`: μ=3.5, σ=0.8 baseline; overridden to μ=7.0, σ=1.5 in
  `crusher_slowdown`).
- Truck speed is `max_speed_kph` per edge multiplied by the truck's
  `loaded_speed_factor` (0.85) when carrying ore and `empty_speed_factor` (1.00)
  when empty.
- Travel-time noise has CV = 0.10 (multiplicative gaussian on per-edge travel
  duration).
- Capacity-1 segments are taken from `edges.csv` `capacity` column.
- The scenario YAMLs specify the dispatch policy (`nearest_available_loader`)
  and tie-breaker (`shortest_expected_cycle_time`), which the model honours.

### Introduced by the modeller

- Loading and dumping samples are drawn from a normal distribution and
  clamped to a 0.1-min floor (truncated normal).
- Travel-time samples are clamped to ≥ 5% of the mean to avoid pathological
  zero / negative durations.
- Per-direction capacity-1 edges are modelled as *independent* SimPy
  resources; the model does not represent head-on contention because the
  data already separates the two directions of every physical lane.
- Trucks do not return to PARK at end of shift; the in-flight cycle at
  `t = 480` is truncated.
- Dispatch evaluates `nearest_available_loader` using *expected* travel time
  on the precomputed shortest-path matrix; tie-breaks pick the loader
  with the shortest expected total time.
- Each replication uses the seed `base_random_seed + 10000 × scenario_index +
  replication_index` so that different scenarios cannot share an RNG path.
- 30 replications per scenario. The 95% confidence interval is computed with
  the small-sample t-distribution (df = 29, t ≈ 2.045).

### Limitations

- Routing is static within a scenario (precomputed shortest-time paths). A
  truck does not opportunistically re-route around a loader queue.
- The truncated normal can underestimate large delays; we do not model heavy-
  tailed durations (long maintenance, washdowns).
- The MAINT and WASTE nodes are present in the topology but never visited by
  the simulated trucks. A real haulage operation would route some loads to
  WASTE; the model's omission biases throughput slightly high in that
  ore-only sense.
- Confidence intervals assume approximate normality of replication-level
  outputs (n = 30, t-distribution); for very skewed metrics the CI may be
  optimistic.

## Performance measures

| Metric | Definition |
| --- | --- |
| `total_tonnes_delivered` | Sum of payloads on `dump_end` events with `time_min ≤ 480`. |
| `tonnes_per_hour` | `total_tonnes_delivered / 8`. |
| `average_truck_cycle_time_min` | Mean of (`next dispatch − previous dispatch`) durations excluding the last (truncated) cycle. |
| `average_truck_utilisation` | Per truck: (loading + dumping + travelling minutes) / 480. Reported as the mean across trucks. |
| `crusher_utilisation` | Crusher busy time / 480. |
| `loader_utilisation[loader_id]` | Loader busy time / 480 per loader. |
| `average_loader_queue_time_min` | Mean wait between `arrive_loader` and `loading_start` over all events in the replication. |
| `average_crusher_queue_time_min` | Mean wait between `arrive_crusher` and `dump_start`. |
| `top_bottlenecks` | Top three resources (any kind) by utilisation. |

All scalar metrics are emitted with two-sided 95% t-CIs across the 30
replications in `summary.json`. Per-replication metrics are written to
`results.csv`.
