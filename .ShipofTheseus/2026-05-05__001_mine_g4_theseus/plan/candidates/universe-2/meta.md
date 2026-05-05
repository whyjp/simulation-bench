---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.22
phase: "06"
phase_name: meta
universe: 2
grade: G4
fingerprint: "P06-uni2-meta-2026-05-05-001-mine-g4"
prev_fingerprint: "P06-contested-2026-05-05-001-mine-g4"
created_at: "2026-05-05T00:09:00Z"
seed_paradigm: "resource-first"
contested_decisions: { "CD-1": "B", "CD-2": "A", "CD-3": "A" }
---

# Universe-2 — Resource-first

Resources are the central abstraction; trucks are passive consumers driven by an external dispatcher. Path computation is per-cycle dynamic (Dijkstra each cycle), allowing runtime closures.

## Code spike (≤50 LOC)

```python
class ResourceWorld:
    def __init__(self, env, scenario):
        self.env = env
        self.loaders = {lid: TimedResource(env, capacity=1) for lid in scenario.loaders}
        self.crusher = TimedResource(env, capacity=1)
        self.edges = {eid: TimedResource(env, capacity=1) for eid in scenario.cap1_edges}

class Dispatcher:
    def assign(self, truck, world):
        # picks loader with min(expected_cycle_time)
        return min(world.loaders, key=lambda lid: world.loaders[lid].queue_len + dist(truck.node, lid))
```

Pros: cleaner resource statistics. Cons: more boilerplate, dynamic Dijkstra slower.
