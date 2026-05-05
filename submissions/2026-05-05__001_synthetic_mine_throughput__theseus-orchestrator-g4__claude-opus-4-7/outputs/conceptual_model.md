# Conceptual Model — Synthetic Mine Throughput

## System boundary

**Included.** A closed-loop fleet of haul trucks moving on a directed road
network between ore loading faces (`LOAD_N`, `LOAD_S`), a primary crusher
(`CRUSH`), and a parking start node (`PARK`).  Capacity-constrained road
segments (the narrow main ramp `E03_*`, single-lane pit access `E07_*`,
`E09_*`, and the crusher approach `E05_*`) are modelled as SimPy resources.

**Excluded.** Maintenance bay routing (`MAINT`), the optional waste dump
(`WASTE`), refuelling, operator shift changes, weather, breakdown processes,
and ore quality variation.  The dispatcher does not anticipate trucks already
en route — it sees only current queue state.

## Entities

- **Trucks** (active SimPy processes) — start empty at `PARK`, repeatedly
  cycle through (loader → crusher → loader) for the 8-hour shift.
- **Ore payloads** — tracked implicitly via `truck.payload_tonnes` (100 t each).

## Resources

- **Loaders** `L_N` (slower 6.5 min, closer to crusher path) and `L_S`
  (faster 4.5 min, longer haul) — `simpy.Resource(capacity=1)` each.
- **Crusher** `D_CRUSH` (3.5 min mean dump) — `simpy.Resource(capacity=1)`.
- **Capacity-1 edges** — every edge with `capacity < 999` is wrapped as
  `simpy.Resource(capacity=edge.capacity)`.  The narrow ramp `E03_UP/DOWN`,
  pit road segments, and the crusher approach are modelled this way.

## Events

`shift_start`, `dispatch` (dispatcher chooses loader),
`load_start`, `load_end`, `dump_start`, `dump_end`.  Travel along each edge
generates an internal acquire/release pair on the corresponding `Resource`
when the edge is capacity-bounded.

## State variables

- per truck: `current_node`, `cycles_completed`, `cycle_durations[]`,
  loaded vs empty status (implicit in the cycle phase).
- per loader: queue arrivals, queue grants, busy time.
- per crusher: queue arrivals, queue grants, busy time.
- per edge (capacity-1): busy time.
- global: `tonnes_delivered`, simulation clock `env.now`.

## Assumptions

**From the data.**

- 12 trucks in `trucks.csv`; baseline uses 8.  Truck speed factors are 1.00
  empty / 0.85 loaded.
- Loader and crusher service times are truncated-normal with the mean and sd
  given in `loaders.csv` and `dump_points.csv`.
- Edge capacities are taken at face value: capacity ≥ 999 means uncongested.
- `travel_time_noise_cv: 0.10` from scenario YAML drives a multiplicative
  per-edge noise factor.

**Introduced.**

- Travel noise is normal with mean 1, CV 0.10, lower-bounded at 0.5 to
  prevent unphysically fast crossings.
- Trucks always start at `PARK` empty — no warm-up shift handover.
- The dispatcher minimises expected cycle time
  `ECT = travel(curr → loader) + len(loader.queue) * mean_load + mean_load`.
- Bidirectional capacity-1 edges are modelled as two independent simplex
  resources (e.g., `E03_UP` and `E03_DOWN` are separate `Resource(1)`).
  This permits opposing traffic to coexist — a simplification.
- The crusher approach is modelled as a capacity-1 segment in addition to the
  crusher service queue.

**Limitations.**

- No truck breakdowns; availability is treated as 1.0 even though the CSV
  carries the field.
- Maintenance routes `J1 ↔ MAINT` are present in the topology but never used.
- Routing decisions are static once a trip starts (no dynamic re-routing
  if a downstream segment is already congested).
- Event log only captures replication 0 of each scenario to keep the file
  bounded; aggregate metrics use all 30 replications.

## Performance measures

| Metric | Definition |
|---|---|
| `total_tonnes_delivered` | Sum of `truck.payload_tonnes` over all completed dumps in the shift. |
| `tonnes_per_hour` | `total_tonnes_delivered / shift_length_hours`. |
| `average_truck_cycle_time_min` | Mean of (cycle end − cycle start) across all completed cycles, all trucks. |
| `truck_utilisation_mean` | Sum of cycle durations / (`shift_minutes` × num_trucks). |
| `crusher_utilisation` | Crusher busy time / shift_minutes. |
| `loader_utilisation[loader_id]` | Loader busy time / shift_minutes. |
| `average_loader_queue_time_min` | Mean queue wait at any loader (mean of per-loader means). |
| `average_crusher_queue_time_min` | Mean queue wait at the crusher. |
| `top_bottlenecks` | Top-5 resources ranked by mean utilisation across reps. |

## Routing and dispatching

- **Routing.** Dijkstra on edge travel time
  (`distance_m / (max_speed_kph * 1000/60 * speed_factor)`) where closed
  edges are pruned.  The Dijkstra result is cached per
  `(src, dst, speed_factor)` for the lifetime of a replication.  When the
  ramp is closed, Dijkstra naturally returns the bypass route via
  `J7 → J8`, which is longer but unblocked.
- **Dispatching.** After every dump, a truck is dispatched to the loader
  that minimises ECT (defined above).  This balances the slow-but-close
  `L_N` against the fast-but-far `L_S`.
