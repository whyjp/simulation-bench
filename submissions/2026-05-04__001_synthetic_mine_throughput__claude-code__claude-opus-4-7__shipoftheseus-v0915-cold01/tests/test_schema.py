"""Schema validation — summary.json conforms to expected/summary_schema.json."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = ROOT.parent.parent  # submissions/<...> -> repo root
SCHEMA_PATH = (REPO_ROOT / "benchmarks" / "001_synthetic_mine_throughput"
               / "expected" / "summary_schema.json")
SUMMARY_PATH = ROOT / "outputs" / "summary.json"


@pytest.mark.skipif(not SUMMARY_PATH.exists(),
                    reason="summary.json not yet produced (run run_experiment.py first)")
def test_summary_json_validates() -> None:
    jsonschema = pytest.importorskip("jsonschema")
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    jsonschema.validate(summary, schema)


@pytest.mark.skipif(not SUMMARY_PATH.exists(),
                    reason="summary.json not yet produced")
def test_summary_has_six_required_scenarios() -> None:
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    required = {"baseline", "trucks_4", "trucks_12",
                "ramp_upgrade", "crusher_slowdown", "ramp_closed"}
    assert required <= set(summary["scenarios"].keys())
