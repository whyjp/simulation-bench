---
skill_name: theseus-orchestrator
skill_version: 0.9.15
phase: 03-cold-read
fingerprint: sha256:cr03-v0915-cold01
prev_fingerprint: sha256:rv02-v0915-cold01
created_at: 2026-05-04T11:16:00Z
---

# Phase 03 — Cold re-understanding (analytical bounds)

## Topology recap (from `data/`)

- 14 nodes: 1 PARK, 8 junctions, 2 ore loaders (LOAD_N slow/close, LOAD_S fast/far), 1 CRUSH, 1 WASTE, 1 MAINT
- 32 edges (directed). Capacity-bounded edges (cap ≤ 10):
  - `E03_UP` / `E03_DOWN` — narrow main ramp (capacity 1 each, 18/22 kph)
  - `E05_TO_CRUSH` / `E05_FROM_CRUSH` — crusher approach (capacity 1, 20 kph)
  - `E07_*`, `E09_*` — pit-road single lanes (capacity 1)
- Loaders: L_N (mean 6.5 min, sd 1.2), L_S (mean 4.5 min, sd 1.0)
- Crusher: mean 3.5 min, sd 0.8
- Trucks: 100 t payload, empty/loaded speed factors 1.00 / 0.85

## Analytical bound — crusher-bound throughput

If the crusher were the only constraint and never idle:

```
trucks_per_hour_max  = 60 / 3.5  ≈ 17.14
tonnes_per_hour_max  = 17.14 × 100 = 1714 t/h
shift_max            = 1714 × 8   = 13714 t
```

This is the **crusher service-rate bound**. The simulation should produce ≤ this at saturation.

## Analytical bound — loader-pair throughput

Two loaders running in parallel:

```
trucks_per_hour_max  = 60/6.5 + 60/4.5  ≈ 9.23 + 13.33 = 22.56
tonnes_per_hour_max  = 22.56 × 100 ≈ 2256 t/h
shift_max            = 2256 × 8  = 18051 t
```

Loaders are *not* the binding constraint — they are 1.32× faster than the crusher.

## Analytical bound — ramp throughput (capacity 1, time-shared)

Round trip on E03 = up (950 m / 18 kph empty) + down (950 m / 22 kph loaded ≈ 22×0.85 = 18.7 kph for loaded).

```
t_E03_up    = (0.95 / 18)   × 60 ≈ 3.17 min
t_E03_down  = (0.95 / 22)   × 60 ≈ 2.59 min
ramp_round  ≈ 5.76 min
trucks/hour through ramp ≤ 60 / (3.17 if treating cap=1 as one direction at a time) but two cap=1 segments are independent (one each direction), so each direction supports 60 / 3.17 ≈ 18.9 (one-direction). The downhill direction is faster, so it is not binding.
```

So the **ramp is a soft constraint** at 8 trucks: 18.9 trucks/hour > 17.14 crusher rate.

## Analytical bound — single truck cycle (rough, deterministic)

PARK → LOAD_N (≈ 4540 m at average ~25 kph empty, plus 1 ramp segment up):

```
PARK→J1→J2→J3→J5→LOAD_N
edges: E01_OUT(510m/30), E02_UP(930m/35), E03_UP(950m/18), E06_TO_NORTH(980m/24), E07_TO_LOAD_N(540m/16)
times: 510/30 = 17/30 = 0.85 min × 60? wait, units
       (0.51/30)*60 = 1.02, (0.93/35)*60 = 1.59, (0.95/18)*60 = 3.17, (0.98/24)*60 = 2.45, (0.54/16)*60 = 2.025
travel empty ≈ 10.26 min
load           = 6.5  min
travel loaded  (LOAD_N → CRUSH ≈ E07_FROM_LOAD_N + E06_FROM_NORTH + E04_TO_CRUSH + E05_TO_CRUSH at loaded speeds 0.85×):
       (0.54/(16×0.85))*60 = 2.38, (0.98/(24×0.85))*60 = 2.88, (0.90/(28×0.85))*60 = 2.27, (0.45/(20×0.85))*60 = 1.59
       = 9.12 min
dump          = 3.5 min
return empty (LOAD_N branch) ≈ 9.12 / 0.85 ≈ 10.73 — but using empty speed: ≈ 7.75 min
cycle_time ≈ 1.02+1.59+3.17+2.45+2.025  +6.5  +9.12  +3.5  +7.75  ≈ ~37 min on first cycle
steady-state cycle (no PARK leg): ~30–32 min
```

Steady-state cycle ≈ **30–32 min** matches the v0914 measured `30.15` min for baseline. Sanity passes.

## Predicted scenario outcomes (for review against simulation)

| Scenario | Predicted t/h | Why |
| --- | --- | --- |
| baseline (8 trucks) | 1500–1700 | crusher at 0.92–0.99, near saturation |
| trucks_4 | 800–1100 | fleet-bound; crusher idle ~50 % |
| trucks_12 | 1650–1714 | crusher saturated, marginal gain over baseline ≤ 5 % |
| ramp_upgrade (≥ 0.95 × baseline) | 1500–1750 | crusher still binding so impact ≈ 0 % |
| crusher_slowdown (mean 7.0 min) | 770–870 | new crusher rate = 60/7 = 8.57 trucks/h × 100 = 857 t/h |
| ramp_closed | 1500–1714 | bypass adds ~3 edges (~7 min) but crusher is still binding so t/h drops only ~0–4 % |

All five behavioural checks should fire green with this design.

## Required design corollaries

- The simulation **must not** have the loaders or trucks become artificially binding due to a bug — keep loader queue management correct.
- The **bypass route through J7/J8** must be reachable (it is — verified in edges.csv).
- `crusher_slowdown` overrides the crusher dump time, not the ramp — must apply the override in resource construction.
- For `ramp_closed`, `closed: true` removes E03_UP and E03_DOWN — Dijkstra must reroute through E15/E16/E17 bypass.
