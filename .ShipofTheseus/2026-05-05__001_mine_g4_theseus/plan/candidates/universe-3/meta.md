---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.22
phase: "06"
phase_name: meta
universe: 3
grade: G4
fingerprint: "P06-uni3-meta-2026-05-05-001-mine-g4"
prev_fingerprint: "P06-contested-2026-05-05-001-mine-g4"
created_at: "2026-05-05T00:10:00Z"
seed_paradigm: "event-first"
contested_decisions: { "CD-1": "C", "CD-2": "C", "CD-3": "B" }
---

# Universe-3 — Event-first

The event_log spec drives module structure. Events are first-class objects; processes emit events; resources are derived from events. Multiprocessing for replications.

## Code spike (≤50 LOC)

```python
@dataclass
class Event:
    time_min: float; replication: int; scenario_id: str
    truck_id: str; event_type: Literal["dispatch","arrive_loader","load_start","load_end",
                                       "arrive_crusher","dump_start","dump_end","return"]
    from_node: str; to_node: str; loaded: bool; payload_tonnes: int

# all simulation behaviour expressed as event-emitting coroutines:
def emit(event_type, **kw):
    recorder.events.append(Event(time_min=env.now, ..., **kw))
```

Hand-coded paths (CD-2=C) for the 4 canonical pairs: PARK→LOAD_N, PARK→LOAD_S, LOAD_N→CRUSH, LOAD_S→CRUSH (and returns).

Pros: rich event log "for free". Cons: hand-coded paths break ramp_closed scenario (no networkx fallback).
