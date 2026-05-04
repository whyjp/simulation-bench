"""Aggregation analysis: 95% CI Student-t and bottleneck identification."""
from __future__ import annotations

from typing import Dict, List

import numpy as np
import pandas as pd
from scipy import stats


def ci95_student_t(values: List[float]) -> Dict[str, float]:
    """Return mean, ci95_low, ci95_high using Student-t (df = n-1)."""
    arr = np.array(values, dtype=float)
    n = len(arr)
    mean = float(arr.mean()) if n else 0.0
    if n < 2:
        return {"mean": mean, "ci95_low": mean, "ci95_high": mean, "std": 0.0, "n": n}
    sd = float(arr.std(ddof=1))
    se = sd / np.sqrt(n)
    tcrit = float(stats.t.ppf(0.975, df=n - 1))
    return {
        "mean": mean,
        "ci95_low": mean - tcrit * se,
        "ci95_high": mean + tcrit * se,
        "std": sd,
        "n": n,
    }


def aggregate_scenario(rows: pd.DataFrame, scenario_cfg: dict) -> Dict:
    """Build the per-scenario block of summary.json."""
    block: Dict = {
        "replications": int(len(rows)),
        "shift_length_hours": float(scenario_cfg.get("simulation", {}).get("shift_length_hours", 8)),
        "fleet_size": int(rows["fleet_size"].iloc[0]) if len(rows) else 0,
    }
    # Detailed stats (mean + 95% CI Student-t + std + n) under `*_stats` keys.
    total_tonnes_stats = ci95_student_t(rows["total_tonnes_delivered"].tolist())
    tph_stats = ci95_student_t(rows["tonnes_per_hour"].tolist())
    cycle_stats = ci95_student_t(rows["average_truck_cycle_time_min"].tolist())
    truck_util_stats = ci95_student_t(rows["average_truck_utilisation"].tolist())
    crusher_util_stats = ci95_student_t(rows["crusher_utilisation"].tolist())
    loader_q_stats = ci95_student_t(rows["average_loader_queue_time_min"].tolist())
    crusher_q_stats = ci95_student_t(rows["average_crusher_queue_time_min"].tolist())

    block["total_tonnes_stats"] = total_tonnes_stats
    block["tonnes_per_hour_stats"] = tph_stats
    block["average_cycle_time_min_stats"] = cycle_stats
    block["truck_utilisation_stats"] = truck_util_stats
    block["crusher_utilisation_stats"] = crusher_util_stats
    block["loader_utilisation"] = {
        "L_N": ci95_student_t(rows["loader_utilisation_L_N"].tolist()),
        "L_S": ci95_student_t(rows["loader_utilisation_L_S"].tolist()),
    }
    block["average_loader_queue_time_min_stats"] = loader_q_stats
    block["average_crusher_queue_time_min_stats"] = crusher_q_stats

    # Edge utilisations: any column starting with "edge_utilisation_"
    edge_util_means: Dict[str, float] = {}
    for col in rows.columns:
        if col.startswith("edge_utilisation_"):
            edge_id = col[len("edge_utilisation_"):]
            edge_util_means[edge_id] = float(rows[col].mean())
    block["edge_utilisation"] = edge_util_means

    # Flat schema-conforming numbers (per benchmark `summary_schema.json`).
    block["total_tonnes_mean"] = total_tonnes_stats["mean"]
    block["total_tonnes_ci95_low"] = total_tonnes_stats["ci95_low"]
    block["total_tonnes_ci95_high"] = total_tonnes_stats["ci95_high"]
    block["tonnes_per_hour_mean"] = tph_stats["mean"]
    block["tonnes_per_hour_ci95_low"] = tph_stats["ci95_low"]
    block["tonnes_per_hour_ci95_high"] = tph_stats["ci95_high"]
    block["average_cycle_time_min"] = cycle_stats["mean"]
    block["truck_utilisation_mean"] = truck_util_stats["mean"]
    block["crusher_utilisation"] = crusher_util_stats["mean"]
    block["average_loader_queue_time_min"] = loader_q_stats["mean"]
    block["average_crusher_queue_time_min"] = crusher_q_stats["mean"]

    # Bottleneck heuristic — widened in v0915 to include capacity-bounded edges.
    bottlenecks: List[Dict] = []
    bottlenecks.append({
        "resource": "crusher",
        "kind": "dump",
        "utilisation_mean": crusher_util_stats["mean"],
        "queue_min_mean": crusher_q_stats["mean"],
    })
    for lid in ("L_N", "L_S"):
        bottlenecks.append({
            "resource": f"loader_{lid}",
            "kind": "loader",
            "utilisation_mean": block["loader_utilisation"][lid]["mean"],
            "queue_min_mean": loader_q_stats["mean"],
        })
    for eid, util in edge_util_means.items():
        bottlenecks.append({
            "resource": f"edge_{eid}",
            "kind": "edge",
            "utilisation_mean": util,
            "queue_min_mean": 0.0,
        })
    bottlenecks.sort(
        key=lambda b: (b["utilisation_mean"], b["queue_min_mean"]),
        reverse=True,
    )
    block["top_bottlenecks"] = bottlenecks[:5]
    return block
