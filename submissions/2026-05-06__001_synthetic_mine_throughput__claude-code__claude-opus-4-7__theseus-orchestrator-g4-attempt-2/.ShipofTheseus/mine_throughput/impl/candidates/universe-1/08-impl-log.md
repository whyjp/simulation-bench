---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "08-impl-log (universe-1)"
fingerprint: "u1-impl-g4-attempt2-v1"
prev_fingerprint: "plan-review-g4-attempt2-v1"
created_at: "2026-05-06T00:14:00Z"
grade: G4
universe: 1
---

# Universe-1 implementation (canonical, winner)

Code for universe-1 is the *actual* shipped code at:

- `code/mine/__init__.py`
- `code/mine/topology.py`
- `code/mine/scenarios.py`
- `code/mine/routing.py`
- `code/mine/sim.py`
- `code/mine/experiment.py`
- `run_experiment.py`

Per HARD-RULE 9.ii canonical-not-stub, the winner candidate carries the real
implementation. `08-impl-log.md` (canonical, sibling directory) details TODO
completion, interfaces realised, and the truck-utilisation bug found and
fixed during T-005.

## Tests written for universe-1

The submission relies on the benchmark's `public_tests/` (5 schema asserts) +
`harness/evaluate_submission.py` (53 automated checks including 6 behavioural
sanity checks) as the test surface. No additional unit tests authored; the
plan-test-surface mapping in plan/06-plan.md §6 routes all relevant
invariants to those external tests, and writing duplicates inside the
submission would not add coverage.
