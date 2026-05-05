"""SimPy discrete-event mine throughput simulation."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import networkx as nx
import numpy as np
import simpy

from mine.routing import edges_along, shortest_time_path
from mine.scenarios import ScenarioConfig
from mine.topology import Topology


PARK_NODE = "PARK"


def _truncnorm_min(rng: np.random.Generator, mean: float, sd: float, floor: float = 0.1) -> float:
    sample = rng.normal(loc=mean, scale=max(sd, 0.0))
    return float(max(floor, sample))


def _travel_time(rng: np.random.Generator, base_min: float, cv: float, loaded_factor: float) -> float:
    """Travel time with multiplicative gaussian noise; scaled by loaded/empty factor."""
    base_eff = base_min / max(loaded_factor, 1e-6)
    noise = rng.normal(loc=1.0, scale=cv)
    return float(max(0.05 * base_eff, base_eff * noise))


@dataclass
class Event:
    time_min: float
    replication: int
    scenario_id: str
    truck_id: str
    event_type: str
    from_node: str = ""
    to_node: str = ""
    location: str = ""
    loaded: int = 0
    payload_tonnes: float = 0.0
    resource_id: str = ""
    queue_length: int = 0


@dataclass
class SimResult:
    scenario_id: str
    replication: int
    seed: int
    events: list[Event] = field(default_factory=list)
    total_tonnes_delivered: float = 0.0
    cycle_times_min: list[float] = field(default_factory=list)
    truck_busy_time: dict[str, float] = field(default_factory=dict)
    crusher_busy_time: float = 0.0
    loader_busy_time: dict[str, float] = field(default_factory=dict)
    loader_queue_waits: dict[str, list[float]] = field(default_factory=dict)
    crusher_queue_waits: list[float] = field(default_factory=list)
    edge_busy_time: dict[str, float] = field(default_factory=dict)
    sim_horizon_min: float = 0.0
    truck_count: int = 0
    completed_dumps: int = 0
    blocked_routes: int = 0


class MineSim:
    def __init__(
        self,
        env: simpy.Environment,
        topology: Topology,
        scenario: ScenarioConfig,
        rng: np.random.Generator,
        replication: int,
    ) -> None:
        self.env = env
        self.topology = topology
        self.scenario = scenario
        self.rng = rng
        self.replication = replication
        self.graph = topology.graph
        self.events: list[Event] = []

        self.cap1_edges: dict[str, simpy.Resource] = {
            eid: simpy.Resource(env, capacity=1) for eid in topology.cap1_edge_ids()
        }

        self.loader_resources: dict[str, simpy.Resource] = {
            l.loader_id: simpy.Resource(env, capacity=int(l.capacity)) for l in topology.loaders.values()
        }
        self.loader_node_to_id: dict[str, str] = {l.node_id: l.loader_id for l in topology.loaders.values()}
        self.loader_node_ids: list[str] = list(self.loader_node_to_id.keys())
        self.loader_id_to_meta = topology.loaders

        self.crusher_dump_id: str | None = None
        for d in topology.dump_points.values():
            if d.type == "crusher":
                self.crusher_dump_id = d.dump_id
                self.crusher_node = d.node_id
                self.crusher_meta = d
                break
        if self.crusher_dump_id is None:
            raise ValueError("No crusher dump point found in topology")
        self.crusher_resource = simpy.Resource(env, capacity=int(self.crusher_meta.capacity))

        self.crusher_busy = 0.0
        self.loader_busy: dict[str, float] = {lid: 0.0 for lid in self.loader_resources}
        self.edge_busy: dict[str, float] = {eid: 0.0 for eid in self.cap1_edges}
        self.truck_busy: dict[str, float] = {}
        self.loader_queue_waits: dict[str, list[float]] = {lid: [] for lid in self.loader_resources}
        self.crusher_queue_waits: list[float] = []

        self.cycle_times: list[float] = []
        self.total_tonnes = 0.0
        self.completed_dumps = 0
        self.blocked_routes = 0

        from dataclasses import replace
        truck_metas = list(topology.trucks[: scenario.truck_count])
        if len(truck_metas) < scenario.truck_count:
            template = topology.trucks[0] if topology.trucks else None
            extra = scenario.truck_count - len(truck_metas)
            for i in range(extra):
                if template is None:
                    break
                truck_metas.append(replace(template, truck_id=f"T_extra_{i:02d}"))

        self.trucks = truck_metas
        for t in self.trucks:
            self.truck_busy[t.truck_id] = 0.0

    def emit(self, **kwargs) -> None:
        ev = Event(
            time_min=float(self.env.now),
            replication=self.replication,
            scenario_id=self.scenario.scenario_id,
            **{k: kwargs[k] for k in kwargs if k in {"truck_id", "event_type", "from_node", "to_node", "location", "loaded", "payload_tonnes", "resource_id", "queue_length"}},
        )
        self.events.append(ev)

    def _expected_loader_time(self, current_node: str, loader_node: str) -> float:
        try:
            _, t = shortest_time_path(self.graph, current_node, loader_node)
            return t
        except nx.NetworkXNoPath:
            return float("inf")

    def pick_loader(self, current_node: str) -> str | None:
        candidates = self.loader_node_ids
        free_first: list[tuple[float, str]] = []
        busy: list[tuple[float, str]] = []
        for ln in candidates:
            lid = self.loader_node_to_id[ln]
            res = self.loader_resources[lid]
            travel = self._expected_loader_time(current_node, ln)
            if travel == float("inf"):
                continue
            tup = (travel, ln)
            if len(res.users) == 0:
                free_first.append(tup)
            else:
                busy.append(tup)
        if free_first:
            free_first.sort()
            return free_first[0][1]
        if busy:
            busy.sort()
            return busy[0][1]
        return None

    def _traverse(self, truck, path: list[str], loaded: bool):
        truck_id = truck.truck_id
        loaded_factor = truck.loaded_speed_factor if loaded else truck.empty_speed_factor
        for u, v, eid in edges_along(path, self.graph):
            base = float(self.graph[u][v]["travel_min"])
            travel_min = _travel_time(self.rng, base, self.scenario.travel_time_noise_cv, loaded_factor)
            if eid in self.cap1_edges:
                res = self.cap1_edges[eid]
                req = res.request()
                yield req
                hold_start = self.env.now
                yield self.env.timeout(travel_min)
                self.edge_busy[eid] += self.env.now - hold_start
                self.truck_busy[truck_id] += travel_min
                res.release(req)
            else:
                yield self.env.timeout(travel_min)
                self.truck_busy[truck_id] += travel_min

    def truck_process(self, truck):
        env = self.env
        truck_id = truck.truck_id
        loaded = False
        current = truck.start_node
        cycle_start = env.now

        self.emit(truck_id=truck_id, event_type="dispatched", from_node=current, to_node=current, location=current, loaded=int(loaded), payload_tonnes=0.0)
        active_start = env.now

        while True:
            if env.now >= self.scenario.shift_length_hours * 60.0:
                break
            loader_node = self.pick_loader(current)
            if loader_node is None:
                self.blocked_routes += 1
                self.emit(truck_id=truck_id, event_type="route_blocked", from_node=current, location=current, loaded=int(loaded))
                yield env.timeout(max(0.0, self.scenario.shift_length_hours * 60.0 - env.now))
                break
            try:
                path, _ = shortest_time_path(self.graph, current, loader_node)
            except nx.NetworkXNoPath:
                self.blocked_routes += 1
                self.emit(truck_id=truck_id, event_type="route_blocked", from_node=current, to_node=loader_node, location=current, loaded=int(loaded))
                yield env.timeout(max(0.0, self.scenario.shift_length_hours * 60.0 - env.now))
                break
            yield from self._traverse(truck, path, loaded)
            current = loader_node

            loader_id = self.loader_node_to_id[loader_node]
            loader_meta = self.loader_id_to_meta[loader_id]
            loader_res = self.loader_resources[loader_id]

            arrive_t = env.now
            self.emit(
                truck_id=truck_id,
                event_type="arrive_loader",
                location=loader_node,
                resource_id=loader_id,
                loaded=int(loaded),
                queue_length=len(loader_res.queue),
            )
            req = loader_res.request()
            yield req
            wait = env.now - arrive_t
            self.loader_queue_waits[loader_id].append(wait)

            self.emit(truck_id=truck_id, event_type="loading_start", location=loader_node, resource_id=loader_id, loaded=int(loaded))
            load_min = _truncnorm_min(self.rng, loader_meta.mean_load_time_min, loader_meta.sd_load_time_min)
            yield env.timeout(load_min)
            self.loader_busy[loader_id] += load_min
            self.truck_busy[truck_id] += load_min
            loader_res.release(req)
            loaded = True
            payload = loader_meta.bucket_capacity_tonnes
            self.emit(
                truck_id=truck_id,
                event_type="loading_end",
                location=loader_node,
                resource_id=loader_id,
                loaded=int(loaded),
                payload_tonnes=payload,
            )

            try:
                path, _ = shortest_time_path(self.graph, current, self.crusher_node)
            except nx.NetworkXNoPath:
                self.blocked_routes += 1
                self.emit(truck_id=truck_id, event_type="route_blocked", from_node=current, to_node=self.crusher_node, location=current, loaded=int(loaded))
                yield env.timeout(max(0.0, self.scenario.shift_length_hours * 60.0 - env.now))
                break
            yield from self._traverse(truck, path, loaded)
            current = self.crusher_node

            arrive_t = env.now
            self.emit(
                truck_id=truck_id,
                event_type="arrive_crusher",
                location=self.crusher_node,
                resource_id=self.crusher_dump_id,
                loaded=int(loaded),
                queue_length=len(self.crusher_resource.queue),
                payload_tonnes=payload,
            )
            req_c = self.crusher_resource.request()
            yield req_c
            wait_c = env.now - arrive_t
            self.crusher_queue_waits.append(wait_c)

            self.emit(truck_id=truck_id, event_type="dump_start", location=self.crusher_node, resource_id=self.crusher_dump_id, loaded=int(loaded), payload_tonnes=payload)
            dump_min = _truncnorm_min(self.rng, self.crusher_meta.mean_dump_time_min, self.crusher_meta.sd_dump_time_min)
            yield env.timeout(dump_min)
            self.crusher_busy += dump_min
            self.truck_busy[truck_id] += dump_min
            self.crusher_resource.release(req_c)
            t_now = env.now
            if t_now <= self.scenario.shift_length_hours * 60.0:
                self.total_tonnes += payload
                self.completed_dumps += 1
            self.emit(
                truck_id=truck_id,
                event_type="dump_end",
                location=self.crusher_node,
                resource_id=self.crusher_dump_id,
                loaded=0,
                payload_tonnes=payload,
            )
            loaded = False
            cycle_end = env.now
            self.cycle_times.append(cycle_end - cycle_start)
            cycle_start = cycle_end

        # truck_busy[truck_id] is incrementally accumulated above (loading + dumping + travelling).
        # Note: code after this comment may not run if SimPy halts at horizon mid-yield.
        return


def simulate(topology: Topology, scenario: ScenarioConfig, *, seed: int, replication: int) -> SimResult:
    env = simpy.Environment()
    rng = np.random.default_rng(seed)
    sim = MineSim(env, topology, scenario, rng, replication)
    horizon = scenario.shift_length_hours * 60.0

    for t in sim.trucks:
        env.process(sim.truck_process(t))

    env.run(until=horizon)

    truck_busy_normalised = {tid: min(b, horizon) for tid, b in sim.truck_busy.items()}
    travelling_per_truck: dict[str, float] = {tid: 0.0 for tid in sim.truck_busy}

    for ev in sim.events:
        pass

    return SimResult(
        scenario_id=scenario.scenario_id,
        replication=replication,
        seed=seed,
        events=sim.events,
        total_tonnes_delivered=float(sim.total_tonnes),
        cycle_times_min=list(sim.cycle_times),
        truck_busy_time=dict(sim.truck_busy),
        crusher_busy_time=float(sim.crusher_busy),
        loader_busy_time=dict(sim.loader_busy),
        loader_queue_waits=dict(sim.loader_queue_waits),
        crusher_queue_waits=list(sim.crusher_queue_waits),
        edge_busy_time=dict(sim.edge_busy),
        sim_horizon_min=horizon,
        truck_count=len(sim.trucks),
        completed_dumps=sim.completed_dumps,
        blocked_routes=sim.blocked_routes,
    )
