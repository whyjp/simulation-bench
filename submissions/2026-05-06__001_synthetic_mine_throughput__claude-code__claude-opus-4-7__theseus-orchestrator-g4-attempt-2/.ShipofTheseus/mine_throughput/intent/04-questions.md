---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "04-questions"
fingerprint: "questions-g4-attempt2-v1"
prev_fingerprint: "cold-reread-g4-attempt2-v1"
created_at: "2026-05-06T00:04:00Z"
grade: G4
---

# Phase 04 — User interview (sole interrupt phase)

> Per HARD-RULE 1 — this is the only phase that may interrupt for clarification.
> Per the user's invocation prompt, all interview answers are pre-baked in the
> orchestrator brief. We record the questions for traceability and the answers
> in `04-answers.md` (autonomy / stack / verification / runtime-prereq).

## Q-G1 (grade selection)

What grade do you want this run executed at?

- (a) G1 Trivial
- (b) G2 Simple
- (c) G3 Standard
- **(d) G4 Complex** ← FORCED by user invocation
- (e) G5 Critical

## Q-A1 (autonomy)

How much autonomy may the harness exercise after this phase?

- **0 interventions** ← FORCED ("0-intervention prompt").

## Q-S1 (stack / language)

What language and toolkit must the simulation use?

- Python + SimPy + numpy + pandas + pyyaml + networkx (constraint from prompt
  + standard sim-bench harness expectation; `scipy` permitted but we will not
  use it to keep the dep set minimal).

## Q-V1 (verification protocol)

Who scores this submission and how?

- **Separate Opus subagent**, invoked via the `evaluate-submission` skill,
  with **zero inherited context**. The subagent runs the standard 8-step
  evaluation: `harness/evaluate_submission.py` + `harness/measure_run.py`,
  inspects outputs, and writes a rubric review.
- The orchestrator (this agent) does NOT self-rate.

## Q-R1 (runtime prereqs)

Are there environmental constraints during the run?

- 45-minute wall-clock budget.
- No internet access.
- Python 3.11+ assumed (matches `__pycache__/cpython-313` evidence in repo).
- Submission must be runnable as `python run_experiment.py` from the
  submission root in a clean environment with `pip install -r requirements.txt`.

## Q-D1..D9 (autonomy decisions)

Recorded in `04-autonomy.md` (decisions taken without user input):

- D1 Replications per scenario: **30** (minimum that satisfies "≥30 reps").
- D2 Dispatch policy: **nearest_available_loader with shortest_expected_cycle_time tie-break**, taken from YAML.
- D3 Routing: **shortest expected travel time on active subgraph** (Dijkstra on `distance_m / speed_mpm`).
- D4 Stochastic distributions: **truncated normal** (clamp at 0.1 min).
- D5 Travel-noise CV: **0.10** (from baseline YAML).
- D6 Edge capacity model: **per-direction Resources for capacity-1 edges**; no head-on contention.
- D7 Event-log scope: **all events, all replications** (no sub-sampling at first; revisit if file > 50 MB).
- D8 Seed derivation: **`base_random_seed + 10000 * scenario_index + replication_index`** (collision-free).
- D9 No animation / topology.png in this attempt (45-min budget).
