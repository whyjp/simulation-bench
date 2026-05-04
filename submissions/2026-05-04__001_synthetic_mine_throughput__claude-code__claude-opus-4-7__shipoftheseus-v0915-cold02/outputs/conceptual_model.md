# Conceptual Model — Synthetic Mine Throughput

## System boundary

**Inside the model**

- Truck dispatch from a starting parking node.
- Travel along the directed road network supplied in `edges.csv`, including
  the narrow ramp `E03_UP` / `E03_DOWN` and the bypass route via `J7` / `J8`.
- Loading at one of two ore loaders (`L_N` at `LOAD_N`, `L_S` at `LOAD_S`).
- Dumping at the primary crusher `D_CRUSH` at node `CRUSH`.
- Capacity constraints on selected road segments and the ramp.
- Stochastic loading, dumping, and travel-time durations.
- An 8-hour shift with `replications` independent runs per scenario.

**Outside the model**

- Truck breakdowns, refuelling, operator shift changes, weather.
- The maintenance bay `MAINT` and the secondary waste dump `WASTE`
  (these nodes exist in the data but are not on any active route in the
  current scenarios).
- Drilling / blasting upstream of the loaders — ore is assumed always
  available at both loaders.
- Crusher downstream processing rate after dump completion.

## Entities

- **Trucks** — one SimPy process per truck. Each truck cycles
  PARK → loader → CRUSH → loader → CRUSH → … until the shift ends.

## Resources

| Resource | SimPy capacity | Source |
|----------|---------------|--------|
| Loader `L_N` | 1 | `loaders.csv` |
| Loader `L_S` | 1 | `loaders.csv` |
| Crusher `D_CRUSH` | 1 | `dump_points.csv` |
| Edge `E03_UP` (ramp up) | 1 | `edges.csv` |
| Edge `E03_DOWN` (ramp down) | 1 | `edges.csv` |
| Edge `E05_TO_CRUSH` / `E05_FROM_CRUSH` | 1 | dump-approach roads |
| Edges `E07_*` / `E09_*` (pit roads) | 1 | single-lane face access |

Edges with `capacity ≥ 999` are treated as unconstrained.

## Events

The following event types appear in `event_log.csv`:

- `dispatch` — truck spawns at start node.
- `arrive_loader` — truck arrives at chosen loader's node.
- `load_start` — truck holds loader resource and begins loading.
- `load_end` — loading complete, truck departs loaded.
- `arrive_crusher` — truck arrives at the crusher node.
- `dump_start` — truck holds crusher resource and begins dumping.
- `dump_end` — dump complete; tonnes counted toward total throughput.
- `route_blocked` — no path exists for a required leg (graceful degradation).

## State variables

- Truck position (current node), loaded flag, in-flight cycle start time.
- Per-resource queue length (visible via `len(resource.queue)`).
- Per-resource cumulative busy time.
- Per-edge cumulative queue waiting time.
- Cumulative tonnes delivered to the crusher.
- Per-truck cumulative queue wait (for utilisation).

## Assumptions

### Derived from the data

- 12 trucks of 100 t payload each are available; scenario `fleet.truck_count`
  picks the first N.
- Loaders L_N (mean 6.5 min) and L_S (mean 4.5 min) are the only ore
  sources in scope (`production.ore_sources`).
- Ramp edges `E03_UP` / `E03_DOWN` have capacity 1 — single-truck
  occupancy at any time, the intended transport bottleneck.
- Pit-road edges `E07` / `E09` and dump-approach edges `E05` are also
  capacity 1.
- Crusher mean dump time is 3.5 min (sd 0.8) in baseline.

### Introduced by us

- Loading and dumping durations follow a **truncated normal** distribution
  with mean and sd from CSV, truncated below at 10 % of the mean (to
  prevent zero / negative samples).
- Travel time on each edge is `distance / speed × noise`, where
  `noise ~ TruncNorm(1.0, scenario.travel_time_noise_cv = 0.10)` truncated
  at 0.1 of the base time.
- Loaded trucks travel at `loaded_speed_factor = 0.85` × edge speed;
  empty trucks at `empty_speed_factor = 1.0` × edge speed.
- The dispatch policy "nearest available loader" is implemented as a
  per-cycle scoring function:
  `(loader_queue_size, expected_full_cycle_time)`
  evaluated against current truck position. Tie-breaks fall back to
  `mean_load_time` and then loader_id alphabetically.
- Each scenario's open subgraph is computed once at scenario startup;
  truck routes are cached `(src, dst) → path` for the duration of the
  scenario. Trucks do not re-plan mid-shift.
- Random seeds are derived deterministically from the scenario index
  and replication index — see Reproducibility below.

## Performance measures

For each replication we record:

| Metric | Definition |
|--------|-----------|
| `total_tonnes_delivered` | Sum of payloads on `dump_end` events at CRUSH |
| `tonnes_per_hour` | `total_tonnes_delivered / shift_hours` |
| `average_truck_cycle_time_min` | Mean duration from dispatch (or post-dump) to next `dump_end` |
| `average_truck_utilisation` | `(shift − total_queue_wait_per_truck) / shift`, averaged across trucks |
| `crusher_utilisation` | `crusher_busy_time / shift` |
| `loader_utilisation[L_N\|L_S]` | `loader_busy_time / shift` |
| `average_loader_queue_time_min` | Mean wait on either loader's queue |
| `average_crusher_queue_time_min` | Mean wait on the crusher queue |
| `top_bottlenecks` | Three largest mean queue waits (crusher, loader, edges) |

For each scenario we report mean and 95 % CI (Student's *t*) over the
replications for `total_tonnes_delivered` and `tonnes_per_hour`.

## Reproducibility

- Per replication: `seed = base_random_seed + scenario_index × 1_000_003 +
  replication_index`. With `base_random_seed = 12345` and 6 scenarios ×
  30 reps, all 180 streams are disjoint.
- All randomness flows through a single `numpy.random.default_rng(seed)`
  instance per replication.
- Re-running the experiment yields bit-exact `summary.json` numbers
  (modulo floating-point determinism on the same Python build).
