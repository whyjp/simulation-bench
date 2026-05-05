# Synthetic Mine Throughput — Submission

Discrete-event SimPy simulation of an open-pit mine haulage system,
estimating ore throughput to the primary crusher over an 8-hour shift
across six required scenarios (30 replications each, deterministic seeds).

Produced for `benchmarks/001_synthetic_mine_throughput` under the
**theseus-orchestrator G4** harness.

## 1. Install

From the submission folder root:

```bash
pip install -r requirements.txt
```

Tested on Python 3.13 (the same `__pycache__` cpython-313 byte-code visible in
the harness directory). Python 3.11+ should also work. Required packages:

- `simpy >= 4.0`
- `numpy >= 1.26`
- `pandas >= 2.0`
- `networkx >= 3.1`
- `pyyaml >= 6.0`

No internet access is required at runtime. No optional packages
(`scipy`, `matplotlib`, `pillow`) are needed.

## 2. Run

From the submission folder root:

```bash
python run_experiment.py
```

Outputs are written to `outputs/`:

```
outputs/
├── conceptual_model.md
├── README.md
├── results.csv
├── summary.json
└── event_log.csv
```

By default the entry point looks for the benchmark data at
`<repo_root>/benchmarks/001_synthetic_mine_throughput/data/`. Override with:

```bash
python run_experiment.py \
    --benchmark-dir <path-to-benchmark> \
    --output-dir   <path-to-outputs> \
    --replications 30 \
    --scenarios    baseline,trucks_4,trucks_12,ramp_upgrade,crusher_slowdown,ramp_closed
```

## 3. Reproducing the required scenarios

The defaults run all six required scenarios with the YAML-specified 30
replications. The seed scheme is deterministic:

```
seed = base_random_seed (12345) + 10000 * scenario_index + replication_index
```

so a fresh clone of this submission produces byte-identical
`results.csv`, `summary.json`, and `event_log.csv`.

## 4. Conceptual model

See `conceptual_model.md` next to this file. Quick summary:

- 15 nodes / 34 edges directed graph parsed from `data/{nodes,edges}.csv`.
- Trucks are SimPy `Process` instances; loaders, the crusher, and capacity-1
  road segments are `Resource(capacity=1)`.
- Truck cycle: `current → loader → CRUSH → loader → CRUSH → ...` until the
  480-minute horizon; the truncated last cycle is excluded from cycle-time
  means; only `dump_end` events with `time_min ≤ 480` count toward throughput.

## 5. Main assumptions

- Loading/dumping times are truncated normals (`max(0.1, N(μ, σ))`) using the
  per-loader / per-dump CSV values.
- Travel times = `(distance_m / max_speed_kph)` (converted to minutes) ÷
  truck speed factor (`0.85` loaded, `1.00` empty), multiplied by `1 + N(0, 0.10)`,
  clamped at 5% of the mean.
- Capacity-1 edges held by a truck for the *full* traversal duration.
- Routing is precomputed shortest-time on the active subgraph (after applying
  scenario edge / node / dump overrides); not queue-aware.
- See `conceptual_model.md` § Assumptions for the full list, separated into
  data-derived and modeller-introduced.

## 6. Routing and dispatching

- **Routing**: NetworkX Dijkstra with edge weight `distance_m / max_speed_kph`
  converted to minutes. Recomputed once per scenario (after closures /
  overrides) and reused by every replication. Failed pathfinding emits a
  `route_blocked` event and the truck idles for the rest of the shift instead
  of crashing the simulation.
- **Dispatching**: `nearest_available_loader` with tie-breaker
  `shortest_expected_cycle_time` (per the baseline scenario YAML). At each
  post-loading dispatch, the truck picks the loader with the shortest
  expected travel time, preferring loaders that are currently idle.

## 7. Key results

All values are means with 95% confidence intervals across 30 replications.

| Scenario | Tonnes / shift (mean) | 95 % CI | t / hour | Avg cycle (min) | Truck util | Crusher util |
| --- | --- | --- | --- | --- | --- | --- |
| baseline (8 trucks) | 12 317 | [12 232, 12 402] | 1 540 | 30.2 | 0.76 | 0.90 |
| trucks_4 | 7 573 | [7 534, 7 612] | 947 | 24.7 | 0.92 | 0.55 |
| trucks_12 | 12 733 | [12 647, 12 820] | 1 592 | 43.2 | 0.54 | 0.93 |
| ramp_upgrade | 12 380 | [12 312, 12 448] | 1 547 | 30.1 | 0.77 | 0.90 |
| crusher_slowdown | 6 417 | [6 349, 6 484] | 802 | 56.3 | 0.48 | 0.94 |
| ramp_closed | 12 357 | [12 286, 12 428] | 1 545 | 30.1 | 0.77 | 0.90 |

For the full per-replication numbers see `results.csv`. For per-scenario CIs
on every reported metric see `summary.json`.

## 8. Operational decision questions

### Q1. Expected ore throughput during the baseline 8-hour shift

**12 317 tonnes per shift, 95% CI [12 232, 12 402]**, i.e. **1 540 t/h** with
8 trucks, the two existing loaders, and a 3.5-min mean dump time. The crusher
runs at 90% utilisation in this configuration.

### Q2. Likely bottlenecks in the haulage system

In the baseline configuration the dominant bottleneck is the **primary
crusher** at 90% utilisation, followed by the southern loader (`L_S`,
~75% utilisation; faster but further so heavily preferred by the
nearest-available-loader policy and ends up most loaded). The narrow main
ramp `E03_UP`/`E03_DOWN` is *not* the operational bottleneck once the trucks
are circulating: trucks only traverse the ramp on their initial trip from
`PARK` to a loader; subsequent loader↔crusher cycles stay entirely within
the upper haul network, so the ramp is utilised only briefly at shift start.

The bottleneck shifts by scenario:

- `trucks_4` — the limit is **fleet size**: crusher utilisation drops to 55%, all loaders idle frequently.
- `trucks_12` — the **crusher** saturates near 93% and the cycle time inflates to 43 min as trucks queue at the crusher.
- `ramp_upgrade` — almost no improvement vs baseline because the ramp was already not the dominant bottleneck (see Q4).
- `crusher_slowdown` — the **crusher** dominates so heavily that throughput collapses to 6 417 t/shift.
- `ramp_closed` — bypass adds modest distance but the upper-network cycles continue normally; throughput is statistically indistinguishable from baseline.

### Q3. Does adding more trucks materially improve throughput, or does the system saturate?

**The system saturates.** Throughput rises from 7 573 t (4 trucks) to
12 317 t (8 trucks) — a gain of 4 744 tonnes — but only to 12 733 t with 12
trucks, an additional 416 tonnes (≈ 3% over baseline). The crusher utilisation
crosses 90% between 8 and 12 trucks and the cycle time inflates from 30 to 43
minutes as trucks queue at the crusher. Adding a ninth+ truck mostly buys
queue length, not output.

### Q4. Would improving the narrow ramp materially improve throughput?

**No.** Throughput rises from 12 317 t (baseline) to 12 380 t (ramp upgraded),
a gain of 63 tonnes (≈ 0.5 %), well within the noise of 30 replications. As
explained in Q2, the narrow ramp is only used at shift start; once trucks are
in the upper haul network they cycle loader↔crusher without descending. The
operational case for upgrading the ramp would have to come from non-modelled
factors (safety, maintenance access, future expansion), not from steady-state
throughput on this fleet configuration.

### Q5. How sensitive is throughput to crusher service time?

**Highly sensitive.** Doubling the mean dump time from 3.5 min to 7.0 min
(scenario `crusher_slowdown`) drops throughput from 12 317 to 6 417 t — a
**48% reduction**. The crusher saturates near 94% utilisation and cycle time
nearly doubles to 56 min as trucks queue. Crusher service time is by far the
strongest lever in this model.

### Q6. Operational impact of losing the main ramp route

**Modest.** Throughput in `ramp_closed` is 12 357 t versus 12 317 t baseline
— statistically indistinguishable. The reroute via the western bypass
(`J2 → J7 → J8 → J4`) adds distance only on the initial `PARK → loader`
leg; subsequent loader↔crusher cycles take place entirely in the upper
haul network and are unaffected by the closure. Operationally the closure
would still warrant attention because the bypass adds shift-start delay and
removes the contingency for trucks that need to descend to maintenance.

## 9. Bottleneck identification (top 3 in baseline, by utilisation)

1. `CRUSH` (crusher), utilisation ≈ 0.90, average queue ≈ 3.4 min.
2. `L_S` (south loader), utilisation ≈ 0.75, average queue ≈ 2.0 min.
3. `L_N` (north loader), utilisation ≈ 0.65, average queue ≈ 5.0 min — note
   the nearest-policy under-uses the slower-but-closer loader, producing
   higher *queues* despite lower utilisation.

The ranking changes by scenario; see `summary.json[scenarios][<id>][top_bottlenecks]`.

## 10. Limitations of the model

- Static (not queue-aware) routing.
- Trucks do not return to PARK at end of shift.
- MAINT and WASTE nodes are not visited.
- Capacity-1 edges have no head-on contention modelled (data separates each direction).
- Truncated normal does not model heavy-tailed delays (breakdowns, weather).
- Confidence intervals assume approximate normality of per-replication outputs.

See `conceptual_model.md` for the canonical limitation list.

## 11. Suggested improvements / further scenarios

- Queue-aware re-dispatch when both loaders have long queues.
- A `loader_speedup` scenario — would show whether the slower loader is
  actually a meaningful bottleneck or simply geometric.
- A `mixed_fleet` scenario — heterogeneous truck payloads to see whether
  splitting the fleet between large/small trucks materially changes total
  shift throughput.
- A real-tail dump-time distribution (log-normal or empirical) — the
  truncated-normal under-models long crusher stalls.
- Multi-shift operation with end-of-shift PARK return modelled explicitly,
  to expose the operational difference between baseline and ramp_closed
  (since the ramp closure makes shift-end harder).
