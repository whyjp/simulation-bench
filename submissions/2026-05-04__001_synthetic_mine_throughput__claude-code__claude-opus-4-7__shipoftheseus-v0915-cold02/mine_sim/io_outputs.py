"""Writers for results.csv, event_log.csv, summary.json."""
from __future__ import annotations

import csv
import json
from dataclasses import asdict
from pathlib import Path
from typing import Iterable

from .metrics import ReplicationResult, ScenarioSummary


RESULTS_COLUMNS = [
    "scenario_id",
    "replication",
    "random_seed",
    "total_tonnes_delivered",
    "tonnes_per_hour",
    "average_truck_cycle_time_min",
    "average_truck_utilisation",
    "crusher_utilisation",
    "average_loader_queue_time_min",
    "average_crusher_queue_time_min",
    "completed_cycles",
    "degraded",
]


EVENT_LOG_COLUMNS = [
    "time_min",
    "replication",
    "scenario_id",
    "truck_id",
    "event_type",
    "from_node",
    "to_node",
    "location",
    "loaded",
    "payload_tonnes",
    "resource_id",
    "queue_length",
]


def write_results_csv(path: Path, results: list[ReplicationResult]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=RESULTS_COLUMNS)
        w.writeheader()
        for r in results:
            w.writerow({
                "scenario_id": r.scenario_id,
                "replication": r.replication,
                "random_seed": r.random_seed,
                "total_tonnes_delivered": round(r.total_tonnes_delivered, 3),
                "tonnes_per_hour": round(r.tonnes_per_hour, 3),
                "average_truck_cycle_time_min": round(r.average_truck_cycle_time_min, 3),
                "average_truck_utilisation": round(r.average_truck_utilisation, 4),
                "crusher_utilisation": round(r.crusher_utilisation, 4),
                "average_loader_queue_time_min": round(r.average_loader_queue_time_min, 3),
                "average_crusher_queue_time_min": round(r.average_crusher_queue_time_min, 3),
                "completed_cycles": r.completed_cycles,
                "degraded": int(bool(r.degraded)),
            })


def write_event_log_csv(path: Path, events: Iterable[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=EVENT_LOG_COLUMNS)
        w.writeheader()
        for ev in events:
            w.writerow({col: ev.get(col, "") for col in EVENT_LOG_COLUMNS})


def write_summary_json(path: Path, summaries: list[ScenarioSummary],
                       benchmark_id: str,
                       key_assumptions: list[str],
                       model_limitations: list[str],
                       additional_scenarios_proposed: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    body = {
        "benchmark_id": benchmark_id,
        "scenarios": {s.scenario_id: _summary_to_dict(s) for s in summaries},
        "key_assumptions": list(key_assumptions),
        "model_limitations": list(model_limitations),
        "additional_scenarios_proposed": list(additional_scenarios_proposed),
    }
    path.write_text(json.dumps(body, indent=2), encoding="utf-8")


def _summary_to_dict(s: ScenarioSummary) -> dict:
    d = asdict(s)
    d.pop("scenario_id", None)
    for k in [
        "total_tonnes_mean",
        "total_tonnes_ci95_low",
        "total_tonnes_ci95_high",
        "tonnes_per_hour_mean",
        "tonnes_per_hour_ci95_low",
        "tonnes_per_hour_ci95_high",
        "average_cycle_time_min",
        "truck_utilisation_mean",
        "crusher_utilisation",
        "average_loader_queue_time_min",
        "average_crusher_queue_time_min",
    ]:
        v = d.get(k)
        if isinstance(v, float):
            d[k] = round(v, 4)
    if isinstance(d.get("loader_utilisation"), dict):
        d["loader_utilisation"] = {k: round(v, 4) for k, v in d["loader_utilisation"].items()}
    return d
