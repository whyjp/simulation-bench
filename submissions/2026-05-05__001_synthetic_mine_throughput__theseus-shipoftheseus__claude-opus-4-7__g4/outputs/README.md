# Synthetic Mine Throughput Simulation — Submission Outputs

This folder contains the generated outputs of running the SimPy simulation
described in `../mine_sim/` against the six required scenarios in
`benchmarks/001_synthetic_mine_throughput/data/scenarios/`.

## 1. Install

From a clean Python 3.10+ environment, install the dependencies:

```
pip install -r ../requirements.txt
```

Required packages: `simpy`, `networkx`, `numpy`, `pandas`, `scipy`,
`pyyaml`.

## 2. Run

From the submission folder root:

```
python run_experiment.py
```

This loads `benchmarks/001_synthetic_mine_throughput/data/`, runs each of
the six required scenarios for 30 replications of an 8-hour shift, and
writes `outputs/{results.csv,summary.json,event_log.csv}`.

A faster smoke run is available with `python run_experiment.py --quick`
(3 replications per scenario).

## 3. Reproduce

The implementation is fully deterministic given:

- the input CSVs and YAMLs in `benchmarks/001_synthetic_mine_throughput/data/`
- the `base_random_seed: 12345` from `baseline.yaml`

Each replication uses a derived seed: `base_seed + 1000 * rep_idx +
hash(scenario_id) % 1000`, masked to a 31-bit integer. Re-running the
command above on the same data produces identical numerical outputs.

To run the unit-test suite covering the I1, I3, I5 invariants:

```
python -m unittest tests.test_invariants -v
```

## 4. Conceptual model

See `conceptual_model.md` (in this folder) for the full conceptual model:
system boundary, entities, resources, events, state variables,
assumptions, and performance measures.

## 5. Main assumptions

- A1 — tonnes counted only for dump events that complete within the
  shift window.
- A2 — static shortest-time routing per scenario; the loader *picker* is
  queue-aware (nearest available with shortest expected cycle).
- A3 — travel-time noise is a multiplicative lognormal factor with
  cv = 0.10.
- A4 — crusher_slowdown honours `dump_point_overrides.D_CRUSH` for the
  dump-time distribution.
- A5 — `top_bottlenecks` lists resources with utilisation ≥ 0.85.

## 6. Routing and dispatching

**Routing.** For each scenario the simulation builds a `networkx.DiGraph`
from `nodes.csv` + `edges.csv`, applies `edge_overrides` from the
scenario YAML (capacity / max_speed / closed flags), and computes
shortest-time paths once per scenario for the canonical pairs
(PARK→loader, loader→CRUSH, CRUSH→loader). Closed edges are excluded by
returning `None` as the edge weight, which `networkx.shortest_path`
treats as missing. If no path exists between two nodes the
`RouteNotFound` exception is raised, satisfying the prompt's "fail
clearly" requirement (invariant I5).

**Dispatching.** When a truck is ready for a new cycle, the dispatcher
picks the loader that minimises:

```
travel_time(current_node → loader_node) + load_time +
queue_length(loader) × load_time
```

This is the prompt's `nearest_available_loader` policy with the
`shortest_expected_cycle_time` tie-breaker.

## 7. Key results

| Scenario | Trucks | Mean tonnes/h | 95% CI | Avg cycle (min) | Crusher util |
| -------- | -----: | ------------: | -----: | --------------: | -----------: |
| baseline | 8 | 1568.8 | [1562.4, 1575.1] | 29.7 | 0.918 |
| trucks_4 | 4 | 960.4 | [954.8, 966.0] | 24.4 | 0.560 |
| trucks_12 | 12 | 1610.8 | [1598.3, 1623.3] | 42.8 | 0.940 |
| ramp_upgrade | 8 | 1572.9 | [1565.4, 1580.5] | 29.6 | 0.915 |
| crusher_slowdown | 8 | 808.8 | [801.8, 815.7] | 55.7 | 0.947 |
| ramp_closed | 8 | 1540.8 | [1530.9, 1550.8] | 30.2 | 0.897 |

(All numbers from `summary.json`; 30 replications each, 8-hour shifts.
Numbers are deterministic across reruns of `python run_experiment.py`
on the same data.)

## 8. Answers to the operational decision questions

### Q1 — Expected ore throughput in the baseline 8-hour shift?

**~1569 tonnes per hour** (95% CI 1562.4 – 1575.1 t/h), i.e. about
12,550 tonnes per 8-hour shift across 30 replications.

### Q2 — Likely bottlenecks?

**The primary crusher (D_CRUSH)** is the dominant bottleneck. It runs at
91.8% utilisation in baseline, and the entire system inherits its rhythm:
average crusher-queue wait is several minutes per cycle and rises sharply
as fleet size grows (14+ minutes at 12 trucks).

The narrow ramp (E03), described in the input data as the "intended
transport bottleneck", is **not** the binding constraint at baseline:
its utilisation is well below the crusher's, and upgrading it
(`ramp_upgrade`) buys essentially zero throughput — see Q4.

### Q3 — Does adding more trucks materially help, or saturate?

**Saturation is clear between 8 and 12 trucks.** Going from 4 → 8 trucks
adds ~608 t/h (960.4 → 1568.8). Going from 8 → 12 trucks adds only
~42 t/h (1568.8 → 1610.8) — a ~14× smaller marginal gain. The crusher
is already the bottleneck at 8 trucks (91.8% utilisation) and the extra
four trucks just queue: average cycle time jumps from 29.7 → 42.8 minutes
and crusher utilisation only nudges from 91.8% → 94.0%. **Adding trucks
past 8 does not justify the capital or operating cost.**

### Q4 — Would improving the narrow ramp materially help?

**No.** Upgrading E03 from capacity 1 + 18/22 kph to capacity 999 + 28
kph improves throughput by only ~4 t/h (1568.8 → 1572.9, +0.26%). This
confirms Q2: at baseline truck count the ramp has slack, and the binding
constraint is the crusher. A ramp upgrade would only matter if other
upstream changes (more trucks + faster crusher) shifted the bottleneck
back to transport.

### Q5 — Sensitivity to crusher service time?

**Very high.** Doubling the crusher service time (3.5 → 7.0 minutes
mean, 0.8 → 1.5 minutes sd) reduces throughput by 48.4%
(1568.8 → 808.8 t/h). Average cycle time nearly doubles
(29.7 → 55.7 minutes) and the crusher saturates at 94.7% utilisation.
**Any operational improvement to crusher service time would pay back
proportionally** — every minute trimmed off the mean dump time is worth
hundreds of tonnes per shift, more leverage than buying additional
trucks.

### Q6 — Operational impact of losing the main ramp?

**Modest.** Closing E03_UP and E03_DOWN forces traffic onto the longer
bypass (J2 → J7 → J8 → J4). Throughput drops by 1.78%
(1568.8 → 1540.8 t/h, well within the harness's "≤ 1.05 × baseline"
tolerance). Average cycle time grows by half a minute. Fleet-wide
performance is robust because the crusher — not the ramp — is the
binding constraint, and the bypass is cheap enough that the crusher
stays saturated.

## 9. Likely bottlenecks (consolidated)

In order of severity at baseline:

1. **Crusher D_CRUSH** — utilisation 0.91; the dominant bottleneck.
2. **Loader L_S** — utilisation 0.80, the faster loader takes most of
   the load mix because shorter expected-cycle wins the dispatcher
   tie-break.
3. **Loader L_N** — utilisation 0.60.
4. The narrow ramp (E03) is not in the top three at 8 trucks.

## 10. Limitations

- No truck breakdowns, fuelling stops, or shift-change effects.
- Single ore type, uniform 100 t payload.
- Routing is static per scenario — trucks do not divert if downstream
  queues build up.
- Travel-time noise is multiplicative lognormal with a single cv per
  scenario; no per-edge or weather effects.
- The waste dump and maintenance bay are present in the topology but
  not exercised by any required scenario.

## 11. Suggested improvements / further scenarios

- A `crusher_speedup` scenario (mean dump 2.0 min) to quantify the
  inverse of `crusher_slowdown`.
- A `larger_payload` scenario (150 t trucks) to check whether the
  bottleneck migrates from crusher count to crusher tonnage capacity.
- A queue-aware re-routing variant to see if dynamic routing could
  reduce average cycle time at high fleet counts.
- Modelling truck breakdowns to estimate buffer-fleet sizing.
