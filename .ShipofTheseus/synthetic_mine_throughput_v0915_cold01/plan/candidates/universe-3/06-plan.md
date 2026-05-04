---
skill_name: theseus-orchestrator
skill_version: 0.9.15
phase: 06-universe-3-plan
fingerprint: sha256:u3p-v0915-cold01
prev_fingerprint: sha256:u3m-v0915-cold01
created_at: 2026-05-04T11:19:25Z
---

# Universe 3 — Plan (stochastic-rigorous)

## Module shape

| Module | Responsibility |
| --- | --- |
| `stochastic/streams.py` | Named substreams (load, dump, travel, dispatch_tiebreak) wrapping `np.random.SeedSequence` |
| `stochastic/antithetic.py` | Antithetic-variate pair generator (each rep i pairs with rep i+N/2 using mirrored uniforms) |
| `stochastic/crn.py` | Common-random-numbers across scenarios for paired t-tests on (baseline, ramp_upgrade) and (baseline, ramp_closed) |
| `mine_sim/*` | as in Universe 1 |
| `report/variance.py` | Paired t-test + Welch's t for unpaired pairs; Bonferroni correction for the 5-comparison family |

## Extra outputs

- `outputs/variance_report.json` — paired CI vs unpaired CI per behavioural-check pair; effect size (Cohen's d).

## Why this is overkill for the benchmark

- The benchmark accepts mean + 95 % CI; variance reduction does not improve the 53 evaluator checks.
- Bonferroni correction is statistically clean but the benchmark scorecard does not request adjusted p-values.
- The estimator's noise is already small (CV ≈ 0.014 at baseline) — variance reduction would shave a few decimals from the CI half-width but not change any conclusion.

## Where the discipline migrates to U1

- `rng.spawn(3)` in `experiment.py` — mirrors the named-substreams idea without a separate package.
- `random_seed` is logged per row in `results.csv` so a downstream operator can re-run any subset and verify bit-stability.
