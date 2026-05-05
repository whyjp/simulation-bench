---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.22
phase: "06"
phase_name: meta
universe: 1
grade: G4
fingerprint: "P06-uni1-meta-2026-05-05-001-mine-g4"
prev_fingerprint: "P06-contested-2026-05-05-001-mine-g4"
created_at: "2026-05-05T00:07:30Z"
seed_paradigm: "domain-first"
contested_decisions: { "CD-1": "A", "CD-2": "B", "CD-3": "A" }
---

# Universe-1 — Domain-first

Truck process is the protagonist. All other entities (loaders, crusher, edges) are passive `simpy.Resource` instances declared inside `simulation.py` as a flat registry. Paths precomputed per scenario.

## Code spike (≤50 LOC)

```python
def truck_proc(env, truck_id, scenario, registry, recorder):
    while env.now < scenario.shift_min:
        loader_id, path_to_loader = pick_loader(env, scenario, registry)
        yield from traverse(env, path_to_loader, registry, recorder, truck_id, loaded=False)
        with registry.loaders[loader_id].request() as req:
            yield req
            yield env.timeout(scenario.load_time(loader_id))
        path_to_crush = scenario.precomputed_paths[(loader_id, "CRUSH")]
        yield from traverse(env, path_to_crush, registry, recorder, truck_id, loaded=True)
        with registry.crusher.request() as req:
            yield req
            yield env.timeout(scenario.dump_time())
            recorder.record_dump(truck_id, env.now, payload=100)
        path_back = scenario.precomputed_paths[("CRUSH", loader_id)]
        yield from traverse(env, path_back, registry, recorder, truck_id, loaded=False)
```

Pros: minimal code, easy to read. Cons: harder to instrument resources separately.
