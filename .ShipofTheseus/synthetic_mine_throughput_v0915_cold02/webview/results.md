---
phase: "12-webview"
tab: results
---

# Results

| Scenario | Mean tonnes | 95 % CI | t/h | Crusher util | Cycle min |
|----------|------------:|---------|----:|-------------:|----------:|
| baseline (8 trucks) | 12 520.0 | [12 449.7, 12 590.3] | 1 565.0 | 0.916 | 29.7 |
| trucks_4 | 7 686.7 | [7 654.5, 7 718.8] | 960.8 | 0.559 | 24.4 |
| trucks_12 | 12 830.0 | [12 742.8, 12 917.2] | 1 603.8 | 0.940 | 42.9 |
| ramp_upgrade | 12 653.3 | [12 568.6, 12 738.1] | 1 581.7 | 0.920 | 29.4 |
| crusher_slowdown | 6 490.0 | [6 429.3, 6 550.7] | 811.3 | 0.947 | 55.7 |
| ramp_closed | 12 440.0 | [12 379.1, 12 500.9] | 1 555.0 | 0.908 | 29.9 |

## Decision-question answers

1. Baseline throughput ≈ **12 520 t/shift** (1 565 t/h).
2. Bottlenecks: **ramp E03_UP** (10.8 min wait) and **crusher** (3.4 min wait, 92 % util).
3. Adding trucks: marginal — 8→12 trucks gives only +2.5 % throughput.
4. Upgrading the ramp: marginal — only +1 % throughput.
5. Crusher service time: **highly sensitive** — doubling it cuts throughput by ~48 %.
6. Closing the ramp: negligible (−0.6 %) thanks to the bypass route.

Authoritative source: `submissions/<dir>/outputs/summary.json`.
