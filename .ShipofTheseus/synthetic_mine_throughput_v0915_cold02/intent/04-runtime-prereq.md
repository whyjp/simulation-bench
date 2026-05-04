---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.16
phase: "04-runtime-prereq"
project: synthetic_mine_throughput_v0915_cold02
fingerprint: sha256-runtime-prereq-v0915-cold02
prev_fingerprint: sha256-verification-v0915-cold02
created_at: 2026-05-04T00:00:09Z
---

# Phase 04 — Runtime prerequisites

## Prerequisites

- Python ≥ 3.10 available as `python`.
- pip-installable internet access (or pre-cached wheels).
- Working directory: repo root (paths are relative to it).

## Install

From `submissions/<dir>/`:

```bash
python -m pip install -r requirements.txt
```

## Files the simulation reads

```
benchmarks/001_synthetic_mine_throughput/data/nodes.csv
benchmarks/001_synthetic_mine_throughput/data/edges.csv
benchmarks/001_synthetic_mine_throughput/data/trucks.csv
benchmarks/001_synthetic_mine_throughput/data/loaders.csv
benchmarks/001_synthetic_mine_throughput/data/dump_points.csv
benchmarks/001_synthetic_mine_throughput/data/scenarios/*.yaml
```

The submission resolves the data dir via either:
1. `--data-dir` CLI flag, or
2. an env var `MINE_DATA_DIR`, or
3. the default repo-relative path.

## Files the simulation writes

```
submissions/<dir>/outputs/results.csv
submissions/<dir>/outputs/summary.json
submissions/<dir>/outputs/event_log.csv
submissions/<dir>/outputs/conceptual_model.md
submissions/<dir>/outputs/README.md
```

## Secrets

None. No credentials, tokens, or external API keys are required or used.

## Network

No network calls beyond `pip install` (pre-run) — the simulation itself runs offline.
