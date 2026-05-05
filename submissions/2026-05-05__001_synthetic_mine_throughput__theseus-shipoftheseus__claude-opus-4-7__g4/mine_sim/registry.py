"""SimPy resource registry for loaders / crusher / capacity-1 edges.

A capacity-1 edge is modelled as a `simpy.Resource(capacity=1)` keyed by
edge_id. Two parallel directed edges with capacity=1 (e.g. E03_UP and
E03_DOWN) get separate resources because they represent traffic in
opposite directions; the data already simplified the physical lane this
way (see prompt note on E03 being "the same physical constraint
simplified as separate edges").
"""

from __future__ import annotations

from dataclasses import dataclass, field

import simpy

from .data_io import Edge, Inputs, Scenario


@dataclass
class ResourceRegistry:
    env: simpy.Environment
    loaders: dict[str, simpy.Resource] = field(default_factory=dict)
    crusher: simpy.Resource | None = None
    edge_capacity: dict[str, simpy.Resource] = field(default_factory=dict)
    busy_periods: dict[str, list[tuple[float, float]]] = field(default_factory=dict)

    def record_busy(self, key: str, t_start: float, t_end: float) -> None:
        self.busy_periods.setdefault(key, []).append((t_start, t_end))

    def utilisation(self, key: str, shift_min: float) -> float:
        periods = self.busy_periods.get(key, [])
        total_busy = sum(b - a for a, b in periods)
        return total_busy / shift_min if shift_min > 0 else 0.0


def build_registry(
    env: simpy.Environment,
    inputs: Inputs,
    scenario: Scenario,
    edges: list[Edge],
) -> ResourceRegistry:
    reg = ResourceRegistry(env=env)
    for lid, loader in inputs.loaders.items():
        reg.loaders[lid] = simpy.Resource(env, capacity=loader.capacity)
    crusher_dump = inputs.dumps["D_CRUSH"]
    reg.crusher = simpy.Resource(env, capacity=crusher_dump.capacity)
    for e in edges:
        if e.capacity == 1 and not e.closed:
            reg.edge_capacity[e.edge_id] = simpy.Resource(env, capacity=1)
    return reg
