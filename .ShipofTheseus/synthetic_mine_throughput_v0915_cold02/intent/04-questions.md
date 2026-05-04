---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.16
phase: "04-questions"
project: synthetic_mine_throughput_v0915_cold02
fingerprint: sha256-questions-v0915-cold02
prev_fingerprint: sha256-cold-read-v0915-cold02
created_at: 2026-05-04T00:00:04Z
---

# Phase 04 — Interview questions (auto-resolved against pre-baked answers)

## Q-G1 — Grade

Which grade applies?

- (a) G1 Trivial
- (b) G2 Simple
- (c) **G3 Standard** ✓
- (d) G4 Complex
- (e) G5 Critical

## Q-D1 — Replications per scenario

Use 30 (the documented minimum) or push higher?

- (a) **30 (matches `replications: 30` in `baseline.yaml`)** ✓
- (b) 50
- (c) 100

## Q-D2 — Routing objective

- (a) **Shortest time on current open subgraph** ✓ (matches scenario YAML)
- (b) Shortest distance
- (c) Static fixed assignment

## Q-D3 — Dispatch policy

- (a) **`nearest_available_loader` with `shortest_expected_cycle_time` tie-break** ✓ (matches scenario YAML)
- (b) Round-robin
- (c) Static partition by truck

## Q-D4 — Travel-time stochasticity

- (a) **Multiplicative truncated-normal with CV 0.10, floor 0.1·base** ✓
- (b) Lognormal CV 0.10
- (c) Deterministic

## Q-D5 — Loading/dumping distribution

- (a) **Truncated normal with mean/sd from CSV, lower bound 0.1·mean** ✓
- (b) Exponential with mean from CSV
- (c) Triangular

## Q-D6 — Per-replication seeding

- (a) **`seed = base_random_seed + scenario_index*1_000_003 + replication`** ✓
- (b) Single global seed reused
- (c) os.urandom

## Q-D7 — Tonnes accounting

- (a) **Count tonnes only on `dump_end` at CRUSH (waste excluded)** ✓
- (b) Count any dump
- (c) Count on load_end

## Q-D8 — Confidence intervals

- (a) **t-distribution 95% CI on per-replication totals** ✓
- (b) Bootstrap percentile
- (c) Normal-approximation CI

## Q-D9 — `ramp_closed` behaviour if any path is broken

- (a) **Reroute via bypass via `nx.shortest_path` on open subgraph; if no path, log `route_blocked` and truck idles** ✓
- (b) Hard-fail the run
- (c) Fall back to forbidden ramp
