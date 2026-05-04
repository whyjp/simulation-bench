"""KPI aggregation and t-distribution 95% CIs."""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from statistics import fmean, pstdev
from typing import Optional

from scipy import stats


@dataclass
class ReplicationResult:
    scenario_id: str
    replication: int
    random_seed: int
    total_tonnes_delivered: float
    tonnes_per_hour: float
    average_truck_cycle_time_min: float
    average_truck_utilisation: float
    crusher_utilisation: float
    loader_utilisation: dict[str, float]
    average_loader_queue_time_min: float
    average_crusher_queue_time_min: float
    edge_queue_wait_min: dict[str, float] = field(default_factory=dict)
    completed_cycles: int = 0
    degraded: bool = False


def t_ci95(values: list[float]) -> tuple[Optional[float], Optional[float]]:
    if len(values) < 2:
        return (None, None)
    mean = fmean(values)
    sd = pstdev(values) * math.sqrt(len(values) / (len(values) - 1))
    if sd == 0:
        return (mean, mean)
    se = sd / math.sqrt(len(values))
    half = stats.t.ppf(0.975, df=len(values) - 1) * se
    return (mean - half, mean + half)


@dataclass
class ScenarioSummary:
    scenario_id: str
    replications: int
    shift_length_hours: float
    total_tonnes_mean: float
    total_tonnes_ci95_low: Optional[float]
    total_tonnes_ci95_high: Optional[float]
    tonnes_per_hour_mean: float
    tonnes_per_hour_ci95_low: Optional[float]
    tonnes_per_hour_ci95_high: Optional[float]
    average_cycle_time_min: float
    truck_utilisation_mean: float
    loader_utilisation: dict[str, float]
    crusher_utilisation: float
    average_loader_queue_time_min: float
    average_crusher_queue_time_min: float
    top_bottlenecks: list[dict[str, object]]


def _safe_mean(xs: list[float]) -> float:
    return fmean(xs) if xs else 0.0


def aggregate(scenario_id: str, shift_minutes: float,
              results: list[ReplicationResult]) -> ScenarioSummary:
    if not results:
        raise ValueError(f"No replications for scenario {scenario_id}")

    totals = [r.total_tonnes_delivered for r in results]
    rates = [r.tonnes_per_hour for r in results]
    cycles = [r.average_truck_cycle_time_min for r in results
              if r.average_truck_cycle_time_min > 0]
    truck_util = [r.average_truck_utilisation for r in results]
    crusher_util = [r.crusher_utilisation for r in results]
    loader_q = [r.average_loader_queue_time_min for r in results]
    crusher_q = [r.average_crusher_queue_time_min for r in results]

    loader_ids: set[str] = set()
    for r in results:
        loader_ids.update(r.loader_utilisation.keys())
    loader_util_mean = {
        lid: _safe_mean([r.loader_utilisation.get(lid, 0.0) for r in results])
        for lid in sorted(loader_ids)
    }

    edge_ids: set[str] = set()
    for r in results:
        edge_ids.update(r.edge_queue_wait_min.keys())
    edge_wait_mean = {
        eid: _safe_mean([r.edge_queue_wait_min.get(eid, 0.0) for r in results])
        for eid in sorted(edge_ids)
    }

    bottlenecks: list[tuple[str, float]] = []
    bottlenecks.append(("crusher_queue", _safe_mean(crusher_q)))
    bottlenecks.append(("loader_queue_overall", _safe_mean(loader_q)))
    for eid, w in edge_wait_mean.items():
        bottlenecks.append((f"edge_{eid}", w))
    bottlenecks.sort(key=lambda kv: kv[1], reverse=True)
    top = [{"resource": k, "mean_wait_time_min": round(v, 3)}
           for k, v in bottlenecks if v > 0][:3]

    tt_lo, tt_hi = t_ci95(totals)
    rt_lo, rt_hi = t_ci95(rates)

    return ScenarioSummary(
        scenario_id=scenario_id,
        replications=len(results),
        shift_length_hours=shift_minutes / 60.0,
        total_tonnes_mean=_safe_mean(totals),
        total_tonnes_ci95_low=tt_lo, total_tonnes_ci95_high=tt_hi,
        tonnes_per_hour_mean=_safe_mean(rates),
        tonnes_per_hour_ci95_low=rt_lo, tonnes_per_hour_ci95_high=rt_hi,
        average_cycle_time_min=_safe_mean(cycles),
        truck_utilisation_mean=_safe_mean(truck_util),
        loader_utilisation=loader_util_mean,
        crusher_utilisation=_safe_mean(crusher_util),
        average_loader_queue_time_min=_safe_mean(loader_q),
        average_crusher_queue_time_min=_safe_mean(crusher_q),
        top_bottlenecks=top,
    )
