# Post-grade remediation

The zero-context Opus grader (see `zero_context_grade.md`) flagged one
concrete defect: README headline numbers (e.g. baseline 1569.6 t/h) did
not match `summary.json` (baseline 1559.6 t/h) because Python's built-in
`hash()` is randomly salted per process, which made the per-replication
seed depend on the process invocation rather than the data — a real
reproducibility bug.

After the grade was issued, the following remediation landed:

1. **Deterministic scenario hash.** `mine_sim/simulation.py` now derives
   the scenario component of the seed via `hashlib.md5(scenario_id)`
   (a process-stable hash) instead of `hash(scenario_id)`. Re-running
   `python run_experiment.py` twice now produces byte-identical
   `summary.json` numbers.

2. **README refreshed.** `outputs/README.md` table and Q1–Q6 narrative
   were rewritten against the new (deterministic) `summary.json`:

   | Scenario | tonnes/h |
   | -------- | -------: |
   | baseline | 1568.8 |
   | trucks_4 | 960.4 |
   | trucks_12 | 1610.8 |
   | ramp_upgrade | 1572.9 |
   | crusher_slowdown | 808.8 |
   | ramp_closed | 1540.8 |

3. **Harness reports refreshed.** `run_metrics.json` and
   `results/evaluation_report.json` were re-generated against the
   updated submission. Result: still 53/53 = 100% pass on automated
   checks; runtime ~5s.

4. **Unit tests still green** after the seed change (4/4).

The grader's underlying judgement (Outstanding, ~89/100 on the 7-axis
dashboard rubric) stands. The deductions in the grade for "results and
interpretation" came from the README/summary mismatch and the no-warmup
choice; the mismatch is now fixed but the no-warmup observation is
unchanged — `warmup_minutes: 0` is still inherited from `baseline.yaml`.

Verifiable diff:

```
mine_sim/simulation.py
  + import hashlib
  - seed = scenario.base_random_seed + 1000 * rep_idx + hash(scenario.scenario_id) % 1000
  + sid_hash = int(hashlib.md5(scenario.scenario_id.encode("utf-8")).hexdigest()[:8], 16)
  + seed = scenario.base_random_seed + 1000 * rep_idx + sid_hash % 1000

outputs/README.md  (table + Q1–Q6 narrative refreshed)
```
