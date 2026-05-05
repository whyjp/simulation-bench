---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "06-plan (universe-2)"
fingerprint: "u2-plan-g4-attempt2-v1"
prev_fingerprint: "u2-meta-g4-attempt2-v1"
created_at: "2026-05-06T00:10:30Z"
grade: G4
universe: 2
---

# Universe 2 — Plan (loser candidate, terse)

Same files as universe-1 except `sim.py` is structured as a single `Scheduler`
class with no per-truck coroutine.

## Files
Same as universe-1 (5 modules + entrypoint + docs).

## Diagrams + interfaces (≥ 1 sequence + ≥ 1 graph + ≥ 3 interfaces)

```mermaid
sequenceDiagram
  participant S as Scheduler
  participant T as Truck (state-machine record)
  participant E as Edge resources
  participant L as Loader
  participant C as Crusher
  S->>S: pop next event
  S->>T: advance state
  T-->>S: requires Resource
  S->>E/L/C: request
  E-->>S: granted at t+wait
  S->>S: schedule (t+wait+travel, T, next_state)
```

```mermaid
graph LR
  scheduler --> resources
  scheduler --> trucks_dict
  scheduler --> routing
```

```python
class Scheduler:
    def step(self) -> None: ...
    def run_until(self, t_end: float) -> None: ...
    def emit(self, event: Event) -> None: ...
```

## TODO DAG

| ID | Task |
| --- | --- |
| T-001 | scaffold modules (same as u1) |
| T-002 | scheduler event-queue (heapq) |
| T-003 | hand-coded resource hold-time semantics for capacity-1 edges |
| T-004 | wire to topology / routing |
| T-005 | replication driver |

## Per-module diagrams + invariants + tests + error policy + impl guidance

(skeleton — all sections present; full bodies not elaborated as this universe loses tournament — sprint-21 inline. Note: invariants table follows u1 with Scheduler.event_queue keyed by `(time, seq, truck_id, next_state)` heap; tests follow u1 surface mapping; error policy identical to u1; impl guidance: implement min-heap with `heapq`, custom resource holds via priority insertion of release events.) <!-- budget-truncated -->
