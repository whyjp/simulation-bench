"""Replication driver — runs N replications for a scenario."""
from __future__ import annotations

from .metrics import ReplicationResult
from .model import run_replication
from .scenario import Scenario
from .topology import Topology


SEED_STRIDE = 1_000_003


def seed_for(scenario: Scenario, scenario_index: int, replication_index: int) -> int:
    return int(scenario.base_seed + scenario_index * SEED_STRIDE + replication_index)


def run_scenario(topology: Topology, scenario: Scenario,
                 scenario_index: int,
                 event_log: list[dict]) -> list[ReplicationResult]:
    results: list[ReplicationResult] = []
    for rep in range(scenario.replications):
        seed = seed_for(scenario, scenario_index, rep)
        r = run_replication(
            topology=topology,
            scenario=scenario,
            replication_index=rep,
            seed=seed,
            event_log=event_log,
            truck_count=scenario.truck_count,
        )
        results.append(r)
    return results
