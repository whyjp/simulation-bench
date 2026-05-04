---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.16
phase: "06-plan"
project: synthetic_mine_throughput_v0915_cold02
fingerprint: sha256-u2-plan-v0915-cold02
prev_fingerprint: sha256-u2-meta-v0915-cold02
created_at: 2026-05-04T00:00:17Z
universe: universe-2
---

# Universe-2 plan — Adapter-first (loser)

## Architecture

A `Dispatcher` SimPy process owns a `simpy.Store` queue of `TruckEvent`
messages. Each truck process publishes "arrived_at_node X" events; the
dispatcher consumes them and emits "depart_to Y" events back via a
per-truck mailbox.

## Modules

- `mine_sim/events.py` — event types (`Dispatched`, `ArrivedLoader`,
  `LoadStarted`, etc.) as dataclasses.
- `mine_sim/dispatcher.py` — central process that owns dispatch policy.
- `mine_sim/truck.py` — minimal generator that follows dispatcher orders.
- `mine_sim/topology.py`, `routing.py`, `metrics.py`, `io_outputs.py` —
  same as universe-1.

## TDD plan

1. Red: `test_dispatcher_assigns_nearest_loader_when_both_idle`.
2. Green: implement matchmaking via priority queue keyed on
   `(loader_queue, expected_cycle_time)`.
3. Red: `test_truck_obeys_redirect_when_route_blocked`.
4. Green: dispatcher routes via Router on open subgraph.
5. Refactor: extract `Policy` strategy interface for future scenarios.

## Why this loses

- For the benchmark's single dispatch policy, the indirection is overhead.
- 2× more files to maintain; 2× more places resource leaks could hide.
- Equally easy to add a new policy in universe-1 by swapping a single
  function.

## What survives

The named event taxonomy from `mine_sim/events.py` lives on as the
event_type column values written by universe-1's `io_outputs.py`.
