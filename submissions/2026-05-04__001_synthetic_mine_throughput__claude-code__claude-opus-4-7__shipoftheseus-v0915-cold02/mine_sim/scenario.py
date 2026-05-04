"""Scenario YAML loader with `inherits: baseline` deep-merge."""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class Scenario:
    scenario_id: str
    description: str
    shift_minutes: float
    replications: int
    base_seed: int
    warmup_minutes: float
    truck_count: int
    travel_noise_cv: float
    routing_objective: str
    allow_bypass: bool
    road_capacity_enabled: bool
    dispatch_policy: str
    tie_breaker: str
    loading_distribution: str
    dumping_distribution: str
    ore_sources: list[str]
    dump_destination: str
    edge_overrides: dict[str, dict[str, Any]] = field(default_factory=dict)
    node_overrides: dict[str, dict[str, Any]] = field(default_factory=dict)
    dump_point_overrides: dict[str, dict[str, Any]] = field(default_factory=dict)
    raw: dict[str, Any] = field(default_factory=dict)


def _deep_merge(base: dict, override: dict) -> dict:
    """Recursively merge override into base. Override wins; lists replace."""
    out = deepcopy(base)
    for k, v in override.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = deepcopy(v)
    return out


def _load_yaml(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Scenario {path} did not parse to a dict")
    return data


def _resolve_inherits(data: dict, scenarios_dir: Path) -> dict:
    parent = data.get("inherits")
    if not parent:
        return data
    parent_path = scenarios_dir / f"{parent}.yaml"
    base = _resolve_inherits(_load_yaml(parent_path), scenarios_dir)
    merged = _deep_merge(base, data)
    merged.pop("inherits", None)
    merged["scenario_id"] = data.get("scenario_id", parent)
    return merged


def load_scenario(path: Path, scenarios_dir: Path | None = None) -> Scenario:
    path = Path(path)
    scenarios_dir = Path(scenarios_dir) if scenarios_dir else path.parent
    raw = _resolve_inherits(_load_yaml(path), scenarios_dir)

    sim = raw.get("simulation", {}) or {}
    routing = raw.get("routing", {}) or {}
    dispatching = raw.get("dispatching", {}) or {}
    stoch = raw.get("stochasticity", {}) or {}
    fleet = raw.get("fleet", {}) or {}
    production = raw.get("production", {}) or {}

    return Scenario(
        scenario_id=raw["scenario_id"],
        description=raw.get("description", ""),
        shift_minutes=float(sim.get("shift_length_hours", 8)) * 60.0,
        replications=int(sim.get("replications", 30)),
        base_seed=int(sim.get("base_random_seed", 12345)),
        warmup_minutes=float(sim.get("warmup_minutes", 0)),
        truck_count=int(fleet.get("truck_count", 8)),
        travel_noise_cv=float(stoch.get("travel_time_noise_cv", 0.10)),
        routing_objective=str(routing.get("objective", "shortest_time")),
        allow_bypass=bool(routing.get("allow_bypass", True)),
        road_capacity_enabled=bool(routing.get("road_capacity_enabled", True)),
        dispatch_policy=str(dispatching.get("policy", "nearest_available_loader")),
        tie_breaker=str(dispatching.get("tie_breaker", "shortest_expected_cycle_time")),
        loading_distribution=str(stoch.get("loading_time_distribution", "normal_truncated")),
        dumping_distribution=str(stoch.get("dumping_time_distribution", "normal_truncated")),
        ore_sources=list(production.get("ore_sources", ["LOAD_N", "LOAD_S"])),
        dump_destination=str(production.get("dump_destination", "CRUSH")),
        edge_overrides=dict(raw.get("edge_overrides", {}) or {}),
        node_overrides=dict(raw.get("node_overrides", {}) or {}),
        dump_point_overrides=dict(raw.get("dump_point_overrides", {}) or {}),
        raw=raw,
    )


def load_all_scenarios(scenarios_dir: Path, scenario_ids: list[str]) -> list[Scenario]:
    scenarios_dir = Path(scenarios_dir)
    return [load_scenario(scenarios_dir / f"{sid}.yaml", scenarios_dir) for sid in scenario_ids]
