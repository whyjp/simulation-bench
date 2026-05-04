---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.16
phase: "04-stack"
project: synthetic_mine_throughput_v0915_cold02
fingerprint: sha256-stack-v0915-cold02
prev_fingerprint: sha256-autonomy-v0915-cold02
created_at: 2026-05-04T00:00:07Z
---

# Phase 04 — Stack

## Languages / runtimes

- Python ≥ 3.10 (matches harness)

## Libraries

| Library | Use | Version pin |
|---------|-----|-------------|
| `simpy` | Discrete-event engine | `>=4.0,<5` |
| `numpy` | RNG streams, statistics | `>=1.24` |
| `pandas` | Results CSV assembly | `>=2.0` |
| `networkx` | Graph routing (shortest path on weighted, possibly disconnected, subgraphs) | `>=3.0` |
| `pyyaml` | Scenario YAML parsing | `>=6.0` |
| `scipy` | t-distribution CI | `>=1.10` |

## Tooling

- `pytest` for local sanity tests of the topology loader and seeding.
- No build step beyond `pip install -r requirements.txt`.

## Why not other stacks

- SimPy is mandated by the prompt.
- `salabim` would also work but SimPy is more standard in the benchmark
  reference text.
- Hand-rolled DES is over-engineered for an 8-hour shift × 30 reps.
