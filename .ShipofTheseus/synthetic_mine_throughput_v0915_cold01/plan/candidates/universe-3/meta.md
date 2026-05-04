---
skill_name: theseus-orchestrator
skill_version: 0.9.15
phase: 06-universe-3-meta
fingerprint: sha256:u3m-v0915-cold01
prev_fingerprint: sha256:tn06-v0915-cold01
created_at: 2026-05-04T11:19:20Z
---

# Universe 3 — Stochastic-rigorous

## Identity

- Theme: variance-reduction-aware experimental design
- Status: not selected
- Score: 35 / 40

## Architecture lens

Treat the simulation as a Monte Carlo estimator. Every random draw passes through a named substream so common-random-numbers (CRN) and antithetic-variate options can be enabled per scenario comparison without restructure.

## Tradeoffs

- (+) Variance reduction halves the n required for the same CI width.
- (+) Future-proof against more aggressive scenario sweeps.
- (−) The benchmark only requires 30 reps and 6 scenarios — the variance-reduction infrastructure is amortised over too few comparisons to be cost-effective.
- (−) Adds a `stochastic/` package with `streams.py`, `antithetic.py` — extra LoC for a benchmark that is not variance-bound.

## What survives into Universe 1

- Multi-stream RNG via `rng.spawn(3)` — `rng_load`, `rng_dump`, `rng_travel`. This single idea captures 80 % of U3's value at 5 % of its LoC cost.
- Per-(scenario, replication) seed scheme so paired comparisons are reproducible.
