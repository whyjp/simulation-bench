# Conceptual Model — Synthetic Mine Throughput

This document specifies the conceptual model that the SimPy implementation
in `mine_sim/` realises.

## 1. System boundary

**Included**

- 12 nodes of the synthetic mine topology: parking (PARK), seven junctions
  (J1..J8 except J9 which is not in the dataset), two ore-loading faces
  (LOAD_N, LOAD_S), the primary crusher (CRUSH), the waste dump (WASTE,
  declared but unused by any required scenario), and a maintenance bay
  (MAINT, declared but unused).
- Trucks (4–12 depending on scenario) doing repeated cycles
  PARK/CRUSH → loader → CRUSH → loader → ... over an 8-hour shift.
- Capacity-1 directed edges modelled as SimPy resources: the narrow ramp
  (E03_UP, E03_DOWN), the crusher approach (E05_TO_CRUSH, E05_FROM_CRUSH),
  and the single-lane pit roads (E07_TO_LOAD_N, E07_FROM_LOAD_N,
  E09_TO_LOAD_S, E09_FROM_LOAD_S).
- Loaders L_N and L_S as constrained resources with capacity 1 and a
  truncated-normal load-time distribution.
- The crusher D_CRUSH as a constrained resource with capacity 1 and a
  truncated-normal dump-time distribution.
- Multiplicative lognormal travel-time noise with cv = 0.10 from
  `baseline.yaml`, applied per traversal.

**Excluded**

- Truck breakdowns, fuelling stops, shift changes.
- Driver fatigue, overtake events.
- Ore-grade variability (uniform 100 t payload per truck).
- Pit-floor blasting cycles.
- Mid-shift scenario re-configuration.
- The waste-dump path (declared in data but never exercised by the six
  required scenarios).

## 2. Entities

| Entity | Cardinality | What it carries |
| ------ | ----------- | --------------- |
| Truck | 4–12 (per scenario.fleet.truck_count) | empty/loaded flag, current node, payload tonnes |
| Loader | 2 (L_N slow-near, L_S fast-far) | service-time distribution, queue |
| Crusher | 1 (D_CRUSH) | service-time distribution, queue |
| Capacity-1 edge | 8 (ramp + crusher approach + pit roads) | single-slot capacity |

The waste dump and maintenance node are present in the topology but no
truck process visits them in the six required scenarios.

## 3. Resources

All constrained resources are `simpy.Resource(capacity=1)`:

- Loaders L_N and L_S
- Crusher D_CRUSH
- The eight capacity-1 directed edges

E03_UP and E03_DOWN are modelled as two independent capacity-1 resources
because the data already simplified the physical single-lane ramp into
two directed edges with capacity 1 each (see prompt note: "the same
physical constraint simplified as separate edges").

## 4. Events

Per truck cycle, the simulation emits the following event types into
`event_log.csv`:

- `dispatch` — truck chooses a loader and starts moving.
- `edge_wait`, `edge_enter`, `edge_exit` — once per capacity-1 edge.
- `arrive_loader` — truck reaches the loader node.
- `load_start`, `load_end` — bracket the loader busy period.
- `arrive_crusher` — truck reaches CRUSH.
- `dump_start`, `dump_end` — bracket the crusher busy period.
- `return` — truck is back available for the next cycle.

## 5. State variables

- Per truck: current node, cycle index, loaded/empty flag.
- Per loader / crusher / capacity-1 edge: busy/idle, queue length,
  cumulative busy time (used to compute utilisation).
- Per replication: cumulative tonnes delivered, cycle records,
  loader-queue waits, crusher-queue waits, full event log.

## 6. Assumptions

**Assumptions derived from the data**

- E03_UP and E03_DOWN are treated as separate capacity-1 resources because
  the data is already split that way (prompt note).
- Travel-time noise multiplicative lognormal cv = 0.10 (from
  `baseline.yaml`).
- Truncated normal for load and dump times (parameters from CSVs).
- Truck count for each scenario is the first N rows of `trucks.csv`
  (since `trucks.csv` has 12 records but baseline uses 8).

**Assumptions introduced by the implementation**

- A1 (window-truncated tonnage): a truck's payload is counted only when the
  dump completes inside the shift window. In-progress dumps at shift end
  are dropped.
- A2 (static routing): paths are precomputed per scenario from the
  topology; trucks do not re-route based on downstream queues. The
  *dispatcher* (loader pick) is, however, queue-aware via expected-cycle
  scoring.
- A3 (lognormal noise): the travel-time noise is exactly multiplicative
  lognormal with the YAML cv.
- A4 (crusher_slowdown override): the slower dump time comes from
  `dump_point_overrides.D_CRUSH` in that scenario; the redundant
  `node_overrides.CRUSH.service_time_*` is ignored.
- A5 (bottleneck rule): the `top_bottlenecks` list is the resources with
  utilisation ≥ 0.85, ordered most-bound first.

**Limitations**

- No breakdowns, no fuelling, no shift changes.
- One ore type, uniform payload.
- No queue-aware re-routing.
- No per-edge heteroscedasticity in travel noise.
- Waste-dump and maintenance routes not exercised.

## 7. Performance measures

For each (scenario, replication) pair:

- `total_tonnes_delivered` (sum of payload over completed dumps in window)
- `tonnes_per_hour` = total / shift_length_hours
- `average_truck_cycle_time_min` (mean of recorded cycle durations)
- `average_truck_utilisation` (Σ cycle_time / (truck_count × shift_min))
- `crusher_utilisation`, `loader_utilisation_*`, `edge_utilisation_*`
- `average_loader_queue_time_min`, `average_crusher_queue_time_min`

For each scenario, the summary aggregates across replications with mean
and 95% confidence intervals using the t-distribution with n−1 degrees of
freedom (`scipy.stats.t.interval`).
