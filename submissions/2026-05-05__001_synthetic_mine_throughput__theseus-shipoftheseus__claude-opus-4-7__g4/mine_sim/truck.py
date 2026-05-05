"""Truck SimPy process — the protagonist of universe-1 (domain-first plan).

Each truck cycles dispatch → travel-empty → load → travel-loaded → dump → return,
emitting events into a `Recorder`. Loading and dumping use truncated normal
times (drawn from the loader / dump_point CSVs); travel times are scaled by
a multiplicative lognormal noise (cv from scenario.stochasticity).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterator

import numpy as np
import simpy

from .data_io import Inputs, Scenario, Truck, Loader
from .graph import RouteNotFound
from .registry import ResourceRegistry


@dataclass
class Event:
    time_min: float
    replication: int
    scenario_id: str
    truck_id: str
    event_type: str
    from_node: str
    to_node: str
    location: str
    loaded: bool
    payload_tonnes: float
    resource_id: str
    queue_length: int


@dataclass
class CycleRecord:
    truck_id: str
    cycle_idx: int
    loader_id: str
    started_min: float
    loaded_at_min: float
    dumped_at_min: float
    payload_tonnes: float

    @property
    def cycle_time_min(self) -> float:
        return self.dumped_at_min - self.started_min


@dataclass
class Recorder:
    scenario_id: str
    rep_idx: int
    events: list[Event] = field(default_factory=list)
    cycles: list[CycleRecord] = field(default_factory=list)
    total_tonnes: float = 0.0
    loader_queue_waits_min: list[float] = field(default_factory=list)
    crusher_queue_waits_min: list[float] = field(default_factory=list)

    def emit(
        self,
        env: simpy.Environment,
        truck_id: str,
        event_type: str,
        from_node: str = "",
        to_node: str = "",
        location: str = "",
        loaded: bool = False,
        payload_tonnes: float = 0.0,
        resource_id: str = "",
        queue_length: int = 0,
    ) -> None:
        self.events.append(Event(
            time_min=round(env.now, 6),
            replication=self.rep_idx,
            scenario_id=self.scenario_id,
            truck_id=truck_id,
            event_type=event_type,
            from_node=from_node,
            to_node=to_node,
            location=location,
            loaded=loaded,
            payload_tonnes=payload_tonnes,
            resource_id=resource_id,
            queue_length=queue_length,
        ))


def _trunc_normal(rng: np.random.Generator, mean: float, sd: float, lo: float = 0.05) -> float:
    """Sample from N(mean, sd) clipped at `lo` to avoid negatives."""
    return max(lo, float(rng.normal(mean, sd)))


def _lognormal_noise(rng: np.random.Generator, cv: float) -> float:
    """Multiplicative travel-time noise factor with mean ≈ 1 and given cv."""
    if cv <= 0:
        return 1.0
    sigma = float(np.sqrt(np.log(1.0 + cv * cv)))
    mu = -0.5 * sigma * sigma
    return float(rng.lognormal(mean=mu, sigma=sigma))


def _pick_loader(
    scenario: Scenario,
    inputs: Inputs,
    reg: ResourceRegistry,
    current_node: str,
    path_lengths: dict[tuple[str, str], float],
) -> str:
    """nearest_available_loader with shortest-expected-cycle-time tie-break.

    Score = expected_travel_to_loader + expected_load_time + expected_queue_wait.
    Lower is better.
    """
    candidates = list(inputs.loaders.keys())
    best = candidates[0]
    best_score = float("inf")
    for lid in candidates:
        loader = inputs.loaders[lid]
        travel = path_lengths.get((current_node, loader.node_id), 0.0)
        queue_len = len(reg.loaders[lid].queue) + len(reg.loaders[lid].users)
        expected_wait = queue_len * loader.mean_load_time_min
        score = travel + loader.mean_load_time_min + expected_wait
        if score < best_score:
            best_score = score
            best = lid
    return best


def _traverse(
    env: simpy.Environment,
    reg: ResourceRegistry,
    rec: Recorder,
    truck_id: str,
    edge_id: str,
    edge_data: dict,
    loaded: bool,
    rng: np.random.Generator,
    cv: float,
) -> Iterator[simpy.Event]:
    """Traverse a single edge; if capacity=1, request the edge resource."""
    base = edge_data["time_loaded_min" if loaded else "time_empty_min"]
    t = base * _lognormal_noise(rng, cv)
    if edge_id in reg.edge_capacity:
        res = reg.edge_capacity[edge_id]
        rec.emit(env, truck_id, "edge_wait", resource_id=edge_id,
                 queue_length=len(res.queue), loaded=loaded)
        with res.request() as req:
            yield req
            t_start = env.now
            rec.emit(env, truck_id, "edge_enter", resource_id=edge_id, loaded=loaded)
            yield env.timeout(t)
            t_end = env.now
            rec.emit(env, truck_id, "edge_exit", resource_id=edge_id, loaded=loaded)
            reg.record_busy(f"edge:{edge_id}", t_start, t_end)
    else:
        yield env.timeout(t)


def truck_proc(
    env: simpy.Environment,
    truck_idx: int,
    truck: Truck,
    scenario: Scenario,
    inputs: Inputs,
    reg: ResourceRegistry,
    g_data: dict,
    path_cache: dict[tuple[str, str, bool], list[str]],
    path_lengths: dict[tuple[str, str], float],
    edge_data_lookup: dict[str, dict],
    rec: Recorder,
    rng: np.random.Generator,
) -> Iterator[simpy.Event]:
    """SimPy process for one truck across the shift."""
    cv = scenario.travel_time_noise_cv
    crusher_node = "CRUSH"
    park = truck.start_node
    cycle_idx = 0

    current_node = park

    while env.now < scenario.shift_min:
        cycle_started = env.now

        # 1) dispatch + pick loader
        loader_id = _pick_loader(scenario, inputs, reg, current_node, path_lengths)
        loader_node = inputs.loaders[loader_id].node_id
        rec.emit(env, truck.truck_id, "dispatch",
                 from_node=current_node, to_node=loader_node,
                 location=current_node, loaded=False, resource_id=loader_id)

        # 2) travel to loader
        for eid in path_cache[(current_node, loader_node, False)]:
            yield from _traverse(env, reg, rec, truck.truck_id, eid,
                                 edge_data_lookup[eid], loaded=False, rng=rng, cv=cv)
        current_node = loader_node
        rec.emit(env, truck.truck_id, "arrive_loader",
                 location=loader_node, loaded=False, resource_id=loader_id,
                 queue_length=len(reg.loaders[loader_id].queue))

        # 3) load
        loader = inputs.loaders[loader_id]
        req_t = env.now
        with reg.loaders[loader_id].request() as req:
            yield req
            wait = env.now - req_t
            rec.loader_queue_waits_min.append(wait)
            rec.emit(env, truck.truck_id, "load_start",
                     location=loader_node, resource_id=loader_id)
            t_start = env.now
            load_t = _trunc_normal(rng, loader.mean_load_time_min, loader.sd_load_time_min)
            yield env.timeout(load_t)
            t_end = env.now
            reg.record_busy(f"loader:{loader_id}", t_start, t_end)
            rec.emit(env, truck.truck_id, "load_end",
                     location=loader_node, loaded=True,
                     payload_tonnes=truck.payload_tonnes, resource_id=loader_id)
        loaded_at = env.now

        # 4) travel loaded to crusher
        for eid in path_cache[(loader_node, crusher_node, True)]:
            yield from _traverse(env, reg, rec, truck.truck_id, eid,
                                 edge_data_lookup[eid], loaded=True, rng=rng, cv=cv)
        current_node = crusher_node
        rec.emit(env, truck.truck_id, "arrive_crusher",
                 location=crusher_node, loaded=True,
                 payload_tonnes=truck.payload_tonnes,
                 resource_id="D_CRUSH",
                 queue_length=len(reg.crusher.queue))

        # 5) dump
        crusher_dump = inputs.dumps["D_CRUSH"]
        # honour crusher_slowdown override on the dump point
        dump_override = scenario.dump_point_overrides.get("D_CRUSH", {})
        mean_dump = float(dump_override.get("mean_dump_time_min", crusher_dump.mean_dump_time_min))
        sd_dump = float(dump_override.get("sd_dump_time_min", crusher_dump.sd_dump_time_min))
        req_t = env.now
        with reg.crusher.request() as req:
            yield req
            wait = env.now - req_t
            rec.crusher_queue_waits_min.append(wait)
            rec.emit(env, truck.truck_id, "dump_start",
                     location=crusher_node, resource_id="D_CRUSH")
            t_start = env.now
            dump_t = _trunc_normal(rng, mean_dump, sd_dump)
            yield env.timeout(dump_t)
            t_end = env.now
            reg.record_busy("crusher:D_CRUSH", t_start, t_end)
            rec.emit(env, truck.truck_id, "dump_end",
                     location=crusher_node, payload_tonnes=truck.payload_tonnes,
                     resource_id="D_CRUSH")
            # Tonnes counted only if the dump completes within the shift window.
            if env.now <= scenario.shift_min:
                rec.total_tonnes += truck.payload_tonnes
                rec.cycles.append(CycleRecord(
                    truck_id=truck.truck_id,
                    cycle_idx=cycle_idx,
                    loader_id=loader_id,
                    started_min=cycle_started,
                    loaded_at_min=loaded_at,
                    dumped_at_min=env.now,
                    payload_tonnes=truck.payload_tonnes,
                ))

        cycle_idx += 1
        # current_node remains crusher_node; next iteration dispatches from CRUSH.
        rec.emit(env, truck.truck_id, "return", location=crusher_node, loaded=False)
