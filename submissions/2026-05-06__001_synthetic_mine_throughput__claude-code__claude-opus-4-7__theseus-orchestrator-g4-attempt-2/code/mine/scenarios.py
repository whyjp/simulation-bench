"""Scenario YAML loader with `inherits` deep-merge + override application."""
from __future__ import annotations

import copy
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from mine.topology import Topology


@dataclass
class ScenarioConfig:
    scenario_id: str
    description: str
    shift_length_hours: float
    replications: int
    base_random_seed: int
    warmup_minutes: float
    routing_objective: str
    allow_bypass: bool
    road_capacity_enabled: bool
    ore_sources: list[str]
    dump_destination: str
    dispatch_policy: str
    dispatch_tie_breaker: str
    loading_distribution: str
    dumping_distribution: str
    travel_time_noise_cv: float
    truck_count: int
    edge_overrides: dict[str, dict[str, Any]] = field(default_factory=dict)
    node_overrides: dict[str, dict[str, Any]] = field(default_factory=dict)
    dump_point_overrides: dict[str, dict[str, Any]] = field(default_factory=dict)


def _deep_merge(base: dict, override: dict) -> dict:
    out = copy.deepcopy(base)
    for k, v in override.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def _resolve_inheritance(name: str, raw: dict[str, dict]) -> dict:
    cfg = raw[name]
    parent_name = cfg.get("inherits")
    if parent_name is None:
        return copy.deepcopy(cfg)
    parent = _resolve_inheritance(parent_name, raw)
    merged = _deep_merge(parent, cfg)
    merged.pop("inherits", None)
    return merged


def load_all_scenarios(scenarios_dir: Path) -> dict[str, ScenarioConfig]:
    scenarios_dir = Path(scenarios_dir)
    raw: dict[str, dict] = {}
    for path in sorted(scenarios_dir.glob("*.yaml")):
        with path.open(encoding="utf-8") as f:
            data = yaml.safe_load(f)
        sid = data.get("scenario_id", path.stem)
        raw[sid] = data

    out: dict[str, ScenarioConfig] = {}
    for sid in raw:
        merged = _resolve_inheritance(sid, raw)
        out[sid] = _build_scenario_config(merged)
    return out


def _build_scenario_config(merged: dict) -> ScenarioConfig:
    sim = merged.get("simulation", {})
    routing = merged.get("routing", {})
    production = merged.get("production", {})
    dispatching = merged.get("dispatching", {})
    stochasticity = merged.get("stochasticity", {})
    fleet = merged.get("fleet", {})

    return ScenarioConfig(
        scenario_id=merged["scenario_id"],
        description=str(merged.get("description", "")),
        shift_length_hours=float(sim.get("shift_length_hours", 8)),
        replications=int(sim.get("replications", 30)),
        base_random_seed=int(sim.get("base_random_seed", 12345)),
        warmup_minutes=float(sim.get("warmup_minutes", 0)),
        routing_objective=str(routing.get("objective", "shortest_time")),
        allow_bypass=bool(routing.get("allow_bypass", True)),
        road_capacity_enabled=bool(routing.get("road_capacity_enabled", True)),
        ore_sources=list(production.get("ore_sources", [])),
        dump_destination=str(production.get("dump_destination", "CRUSH")),
        dispatch_policy=str(dispatching.get("policy", "nearest_available_loader")),
        dispatch_tie_breaker=str(dispatching.get("tie_breaker", "shortest_expected_cycle_time")),
        loading_distribution=str(stochasticity.get("loading_time_distribution", "normal_truncated")),
        dumping_distribution=str(stochasticity.get("dumping_time_distribution", "normal_truncated")),
        travel_time_noise_cv=float(stochasticity.get("travel_time_noise_cv", 0.10)),
        truck_count=int(fleet.get("truck_count", 8)),
        edge_overrides=copy.deepcopy(merged.get("edge_overrides", {}) or {}),
        node_overrides=copy.deepcopy(merged.get("node_overrides", {}) or {}),
        dump_point_overrides=copy.deepcopy(merged.get("dump_point_overrides", {}) or {}),
    )


def apply_overrides(topology: Topology, scenario: ScenarioConfig) -> Topology:
    """Return a deep-copied topology with scenario overrides applied."""
    t = topology.deepcopy()

    for edge_id, ovr in scenario.edge_overrides.items():
        if edge_id in t.edges:
            e = t.edges[edge_id]
            if "capacity" in ovr:
                e.capacity = float(ovr["capacity"])
            if "max_speed_kph" in ovr:
                e.max_speed_kph = float(ovr["max_speed_kph"])
            if "closed" in ovr:
                e.closed = bool(ovr["closed"])

    for node_id, ovr in scenario.node_overrides.items():
        if node_id in t.nodes:
            n = t.nodes[node_id]
            if "service_time_mean_min" in ovr:
                n.service_time_mean_min = float(ovr["service_time_mean_min"])
            if "service_time_sd_min" in ovr:
                n.service_time_sd_min = float(ovr["service_time_sd_min"])

    for dump_id, ovr in scenario.dump_point_overrides.items():
        if dump_id in t.dump_points:
            d = t.dump_points[dump_id]
            if "mean_dump_time_min" in ovr:
                d.mean_dump_time_min = float(ovr["mean_dump_time_min"])
            if "sd_dump_time_min" in ovr:
                d.sd_dump_time_min = float(ovr["sd_dump_time_min"])

    t.graph = t.active_graph()
    return t
