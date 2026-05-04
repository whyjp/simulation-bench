"""SimPy discrete-event model for a single replication."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import numpy as np
import simpy

from .metrics import ReplicationResult
from .routing import Router
from .scenario import Scenario
from .topology import Topology, TruckMeta


KEY_EVENT_TYPES = {
    "dispatch", "arrive_loader", "load_start", "load_end",
    "arrive_crusher", "dump_start", "dump_end", "route_blocked",
}


@dataclass
class _LoaderState:
    loader_id: str
    node_id: str
    mean_load_time_min: float
    sd_load_time_min: float
    bucket_capacity_tonnes: float
    resource: simpy.Resource
    busy_min: float = 0.0
    queue_waits: list[float] = None  # type: ignore[assignment]


@dataclass
class _CrusherState:
    dump_id: str
    node_id: str
    mean_dump_time_min: float
    sd_dump_time_min: float
    resource: simpy.Resource
    busy_min: float = 0.0
    queue_waits: list[float] = None  # type: ignore[assignment]


class MineModel:
    """Builds resources from topology+scenario and runs a single replication."""

    def __init__(self, env: simpy.Environment, topology: Topology,
                 scenario: Scenario, router: Router,
                 rng: np.random.Generator,
                 event_log: list[dict],
                 replication_index: int) -> None:
        self.env = env
        self.topology = topology
        self.scenario = scenario
        self.router = router
        self.rng = rng
        self.events = event_log
        self.replication = replication_index

        # Loader resources
        self.loaders: dict[str, _LoaderState] = {}
        for lm in topology.loaders:
            self.loaders[lm.loader_id] = _LoaderState(
                loader_id=lm.loader_id,
                node_id=lm.node_id,
                mean_load_time_min=lm.mean_load_time_min,
                sd_load_time_min=lm.sd_load_time_min,
                bucket_capacity_tonnes=lm.bucket_capacity_tonnes,
                resource=simpy.Resource(env, capacity=lm.capacity),
                queue_waits=[],
            )

        # Crusher = dump point co-located at scenario.dump_destination
        crusher_meta = next((d for d in topology.dump_points
                             if d.node_id == scenario.dump_destination),
                            topology.dump_points[0])
        mean_dump = crusher_meta.mean_dump_time_min
        sd_dump = crusher_meta.sd_dump_time_min
        # Apply dump_point_overrides
        if crusher_meta.dump_id in scenario.dump_point_overrides:
            ov = scenario.dump_point_overrides[crusher_meta.dump_id]
            mean_dump = float(ov.get("mean_dump_time_min", mean_dump))
            sd_dump = float(ov.get("sd_dump_time_min", sd_dump))
        # Apply node_overrides for the crusher node (alt path)
        if scenario.dump_destination in scenario.node_overrides:
            ov = scenario.node_overrides[scenario.dump_destination]
            mean_dump = float(ov.get("service_time_mean_min", mean_dump))
            sd_dump = float(ov.get("service_time_sd_min", sd_dump))
        self.crusher = _CrusherState(
            dump_id=crusher_meta.dump_id,
            node_id=crusher_meta.node_id,
            mean_dump_time_min=mean_dump,
            sd_dump_time_min=sd_dump,
            resource=simpy.Resource(env, capacity=crusher_meta.capacity),
            queue_waits=[],
        )

        # Capacity-constrained edge resources (capacity < 999) from open subgraph
        self.edge_resources: dict[str, simpy.Resource] = {}
        self.edge_waits: dict[str, list[float]] = {}
        if scenario.road_capacity_enabled:
            for _, _, data in router.graph.edges(data=True):
                cap = int(data.get("capacity", 999))
                if cap < 999:
                    eid = data["edge_id"]
                    self.edge_resources[eid] = simpy.Resource(env, capacity=cap)
                    self.edge_waits[eid] = []

        # Bookkeeping
        self.tonnes_total: float = 0.0
        self.completed_cycles: int = 0
        # Per-truck wait time = loader queue + crusher queue + edge queues
        self.truck_wait_min: dict[str, float] = {}
        self.truck_cycle_times: list[float] = []
        # Per-truck trip-block log so we know if a truck got stuck
        self.degraded: bool = False

    # ------------------------------ Stochastics ------------------------------

    def _truncnorm(self, mean: float, sd: float, floor_factor: float = 0.1) -> float:
        if mean <= 0:
            return 0.0
        if sd <= 0:
            return mean
        floor = floor_factor * mean
        for _ in range(8):
            x = float(self.rng.normal(mean, sd))
            if x >= floor:
                return x
        return floor

    def _travel_noise(self, cv: float) -> float:
        if cv <= 0:
            return 1.0
        for _ in range(8):
            x = float(self.rng.normal(1.0, cv))
            if x >= 0.1:
                return x
        return 0.1

    # -------------------------------- Logging --------------------------------

    def _log(self, event_type: str, *, truck_id: str = "",
             from_node: str = "", to_node: str = "", location: str = "",
             loaded: bool = False, payload_tonnes: float | str = "",
             resource_id: str = "", queue_length: int | str = "") -> None:
        if event_type not in KEY_EVENT_TYPES:
            return
        self.events.append({
            "time_min": round(float(self.env.now), 4),
            "replication": self.replication,
            "scenario_id": self.scenario.scenario_id,
            "truck_id": truck_id,
            "event_type": event_type,
            "from_node": from_node,
            "to_node": to_node,
            "location": location,
            "loaded": int(bool(loaded)),
            "payload_tonnes": payload_tonnes,
            "resource_id": resource_id,
            "queue_length": queue_length,
        })

    # ------------------------------- Dispatch -------------------------------

    def _choose_loader(self, current_node: str, truck: TruckMeta) -> Optional[str]:
        best_id = None
        best_score: tuple | None = None
        for lid, ls in self.loaders.items():
            plan_to = self.router.shortest_path(current_node, ls.node_id)
            if plan_to is None:
                continue
            plan_back = self.router.shortest_path(ls.node_id, self.scenario.dump_destination)
            if plan_back is None:
                continue
            queue_size = len(ls.resource.queue) + ls.resource.count
            travel_to = plan_to.total_time_min / max(truck.empty_speed_factor, 0.01)
            travel_back = plan_back.total_time_min / max(truck.loaded_speed_factor, 0.01)
            cycle = travel_to + ls.mean_load_time_min + travel_back
            score = (queue_size, cycle, ls.mean_load_time_min, lid)
            if best_score is None or score < best_score:
                best_score = score
                best_id = lid
        return best_id

    # ------------------------------- Travel ---------------------------------

    def _travel(self, truck: TruckMeta, src: str, dst: str, *, loaded: bool):
        env = self.env
        plan = self.router.shortest_path(src, dst)
        if plan is None:
            self._log("route_blocked", truck_id=truck.truck_id,
                      from_node=src, to_node=dst, location=src, loaded=loaded)
            self.degraded = True
            # Idle until shift ends; SimPy will yield us out at env.run(until)
            yield env.timeout(self.scenario.shift_minutes)
            return

        speed_factor = truck.loaded_speed_factor if loaded else truck.empty_speed_factor
        for u, v, eid in zip(plan.nodes[:-1], plan.nodes[1:], plan.edges):
            base = self.router.edge_travel_min(eid)
            adj = base / max(speed_factor, 0.01)
            travel_min = adj * self._travel_noise(self.scenario.travel_noise_cv)

            if eid in self.edge_resources:
                req_start = env.now
                with self.edge_resources[eid].request() as req:
                    yield req
                    wait = env.now - req_start
                    self.edge_waits[eid].append(wait)
                    self.truck_wait_min[truck.truck_id] = self.truck_wait_min.get(truck.truck_id, 0.0) + wait
                    yield env.timeout(travel_min)
            else:
                yield env.timeout(travel_min)

    # ------------------------------- Truck cycle ----------------------------

    def truck_process(self, truck: TruckMeta):
        env = self.env
        current_node = truck.start_node

        self._log("dispatch", truck_id=truck.truck_id,
                  from_node="", to_node=current_node, location=current_node,
                  loaded=False)

        while True:
            cycle_start = env.now

            # 1. choose loader
            loader_id = self._choose_loader(current_node, truck)
            if loader_id is None:
                self._log("route_blocked", truck_id=truck.truck_id,
                          location=current_node, loaded=False)
                self.degraded = True
                yield env.timeout(self.scenario.shift_minutes)
                return
            ls = self.loaders[loader_id]

            # 2. travel to loader
            yield from self._travel(truck, current_node, ls.node_id, loaded=False)
            current_node = ls.node_id

            self._log("arrive_loader", truck_id=truck.truck_id,
                      location=current_node, loaded=False, resource_id=loader_id)

            # 3. request loader → load
            req_start = env.now
            with ls.resource.request() as req:
                yield req
                wait = env.now - req_start
                ls.queue_waits.append(wait)
                self.truck_wait_min[truck.truck_id] = self.truck_wait_min.get(truck.truck_id, 0.0) + wait

                self._log("load_start", truck_id=truck.truck_id,
                          location=current_node, loaded=False, resource_id=loader_id)
                load_time = self._truncnorm(ls.mean_load_time_min, ls.sd_load_time_min)
                busy_start = env.now
                yield env.timeout(load_time)
                ls.busy_min += env.now - busy_start

                self._log("load_end", truck_id=truck.truck_id,
                          location=current_node, loaded=True, resource_id=loader_id,
                          payload_tonnes=truck.payload_tonnes)

            # 4. travel to crusher (loaded)
            yield from self._travel(truck, current_node, self.scenario.dump_destination, loaded=True)
            current_node = self.scenario.dump_destination

            self._log("arrive_crusher", truck_id=truck.truck_id,
                      location=current_node, loaded=True, resource_id=self.crusher.dump_id)

            # 5. request crusher → dump
            req_start = env.now
            with self.crusher.resource.request() as req:
                yield req
                wait = env.now - req_start
                self.crusher.queue_waits.append(wait)
                self.truck_wait_min[truck.truck_id] = self.truck_wait_min.get(truck.truck_id, 0.0) + wait

                self._log("dump_start", truck_id=truck.truck_id,
                          location=current_node, loaded=True, resource_id=self.crusher.dump_id)
                dump_time = self._truncnorm(self.crusher.mean_dump_time_min,
                                            self.crusher.sd_dump_time_min)
                busy_start = env.now
                yield env.timeout(dump_time)
                self.crusher.busy_min += env.now - busy_start

                # Tonnes counted only at dump_destination
                if current_node == self.scenario.dump_destination:
                    self.tonnes_total += truck.payload_tonnes
                self.completed_cycles += 1
                self.truck_cycle_times.append(env.now - cycle_start)

                self._log("dump_end", truck_id=truck.truck_id,
                          location=current_node, loaded=False, resource_id=self.crusher.dump_id,
                          payload_tonnes=truck.payload_tonnes)
            # loop


def run_replication(topology: Topology, scenario: Scenario,
                    replication_index: int, seed: int,
                    event_log: list[dict],
                    truck_count: int) -> ReplicationResult:
    env = simpy.Environment()
    rng = np.random.default_rng(seed)
    router = Router(topology, scenario)
    model = MineModel(env, topology, scenario, router, rng,
                      event_log, replication_index)
    trucks = topology.trucks[:truck_count]
    for t in trucks:
        env.process(model.truck_process(t))

    env.run(until=scenario.shift_minutes)

    shift = scenario.shift_minutes
    # Loader util
    loader_util = {lid: min(1.0, ls.busy_min / shift) for lid, ls in model.loaders.items()}
    # Crusher util
    crusher_util = min(1.0, model.crusher.busy_min / shift)
    # Truck util = (shift - wait) / shift, mean across trucks
    if trucks:
        per_truck_util = []
        for t in trucks:
            wait = model.truck_wait_min.get(t.truck_id, 0.0)
            per_truck_util.append(max(0.0, min(1.0, (shift - wait) / shift)))
        truck_util_mean = sum(per_truck_util) / len(per_truck_util)
    else:
        truck_util_mean = 0.0

    avg_loader_q = (sum(sum(ls.queue_waits) for ls in model.loaders.values())
                    / max(1, sum(len(ls.queue_waits) for ls in model.loaders.values())))
    avg_crusher_q = (sum(model.crusher.queue_waits) / max(1, len(model.crusher.queue_waits)))
    cycle_mean = (sum(model.truck_cycle_times) / len(model.truck_cycle_times)
                  if model.truck_cycle_times else 0.0)
    edge_wait_mean = {eid: (sum(ws) / max(1, len(ws)))
                      for eid, ws in model.edge_waits.items() if ws}

    return ReplicationResult(
        scenario_id=scenario.scenario_id,
        replication=replication_index,
        random_seed=seed,
        total_tonnes_delivered=model.tonnes_total,
        tonnes_per_hour=model.tonnes_total / (shift / 60.0),
        average_truck_cycle_time_min=cycle_mean,
        average_truck_utilisation=truck_util_mean,
        crusher_utilisation=crusher_util,
        loader_utilisation=loader_util,
        average_loader_queue_time_min=avg_loader_q,
        average_crusher_queue_time_min=avg_crusher_q,
        edge_queue_wait_min=edge_wait_mean,
        completed_cycles=model.completed_cycles,
        degraded=model.degraded,
    )
