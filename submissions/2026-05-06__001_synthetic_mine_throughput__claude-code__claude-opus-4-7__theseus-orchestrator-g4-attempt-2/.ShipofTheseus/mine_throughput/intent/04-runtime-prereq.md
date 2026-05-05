---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "04-runtime-prereq"
fingerprint: "runtime-prereq-g4-attempt2-v1"
prev_fingerprint: "verification-g4-attempt2-v1"
created_at: "2026-05-06T00:05:30Z"
grade: G4
---

# Phase 04 — Runtime prerequisites

## Required binaries

- `python` (3.11+) on PATH.
- `pip` (for one-shot install of requirements; offline if wheels cached).

## Required Python packages

```
simpy>=4.0
numpy>=1.26
pandas>=2.0
networkx>=3.1
pyyaml>=6.0
```

(`scipy`, `matplotlib`, `pillow` are NOT required — see `04-stack.md`.)

## Filesystem prerequisites

- Read access: `benchmarks/001_synthetic_mine_throughput/data/`.
- Write access: submission folder, `outputs/`, `results/`.

## Network prerequisites

- **None**. Run is offline. Pip install must succeed against an existing wheel
  cache or pre-installed environment. The submission's README will document the
  manual `pip install -r requirements.txt` step explicitly.

## Security gate (only allowed interrupt outside Phase 04)

If an attempted action would commit a real secret, the orchestrator interrupts
to ask. None expected on this benchmark.

## Wall-clock budget (45 min)

| Bucket | Allocation |
| --- | --- |
| Phases 00–05 (intent / review / cold-read) | ≤ 6 min |
| Phase 06 plan (multiverse 2–3 candidates) | ≤ 6 min |
| Phase 07 plan re-read | ≤ 1 min |
| Phase 08 impl (winner universe + tests) | ≤ 18 min |
| Phase 09 gates + Phase 10 sprint (1 lap) | ≤ 8 min |
| Phase 11–13 (bisect / theseus-view / interactive-viewer) | ≤ 3 min (skeleton) |
| Phase 14 handoff + scoring delegation | ≤ 3 min |

If a bucket overflows, downstream buckets must absorb — sprint loops are the
flex zone.
