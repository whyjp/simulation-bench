# Reviewer Form: Synthetic Mine Throughput

Submission: `2026-05-05__001_synthetic_mine_throughput__theseus-orchestrator-g4__claude-opus-4-7`

Reviewer: opus zero-context (subagent)

Date: 2026-05-05

## Automated report

- Automated report file: `results/evaluation_report.json`
- Runtime seconds: 1.47s (7 scenarios x 30 reps; 4005 events; 210 result rows)
- Python LOC: 1298 total / 1047 code (single-file `run_experiment.py`)
- Required scenarios present: all 6 required (`baseline`, `trucks_4`, `trucks_12`, `ramp_upgrade`, `crusher_slowdown`, `ramp_closed`) plus optional `loader_n_upgrade`
- Behavioural checks passed: 6/6 (`trucks_12_gt_trucks_4`, `baseline_gt_trucks_4`, `ramp_upgrade_ge_baseline`, `crusher_slowdown_lt_baseline`, `ramp_closed_le_baseline`, `truck_count_saturation_plausible`)
- Public pytest suite: 5/5 PASS
- Automated checks: 57/57 PASS (pass rate 1.00)
- Token usage method: not supplied (`token_usage.json` absent; dashboard will show `unrecorded`)

## Human quality score

| Category | Max | Score | Notes |
|---|---:|---:|---|
| Conceptual modelling | 20 | 18 | `outputs/conceptual_model.md` covers system boundary, entities, resources, events, state, separated data-derived vs. introduced assumptions, performance measures, routing/dispatch policy. Minor gap: events list omits explicit travel-arrival event. |
| Data and topology handling | 15 | 14 | All 5 CSVs and YAML scenarios loaded (run_experiment.py:128-247); Dijkstra reads edges/nodes; capacity-1 segments (E03_*, E05_*, E07_*, E09_*) become SimPy Resources (l. 516); ramp_closed correctly forces bypass via J7-J8 because closed edges are pruned (l. 280-285, 291). Minor: bidirectional capacity-1 edges modelled as two simplex resources (documented limitation). |
| Simulation correctness | 20 | 18 | Genuine SimPy DES: `simpy.Environment` + `Resource` + `env.process` + `env.timeout` + `env.run(until=shift_minutes)` (l. 457, 490, 507, 614, 711). Trucks are active processes (l. 580-649); load-haul-dump-return cycle coherent; tonnes recorded ONLY on completed dump (l. 636-637). Crusher utilisation 0.92, plausible queueing observed. Minor: edge resource released manually outside `with` block (l. 675-680) works but is non-idiomatic. |
| Experimental design | 15 | 14 | 30 reps/scenario; seed = `base_random_seed + rep` (l. 797); Student-t 95% CIs computed manually without scipy (l. 822-854); travel-time CV=0.10 stochastic, truncated-normal load/dump times. Warmup chosen as 0 (documented). All scenarios reproducible. Minor: warmup choice not justified beyond defaulting to scenario YAML. |
| Results and interpretation | 15 | 13 | `outputs/README.md` answers all six decision questions inline using live numbers (`decision_question_summary` l. 1191-1227). Bottleneck ranking with utilisations is sensible (crusher 0.92 > L_S 0.85 > L_N 0.54). Saturation 8->12 (+217 t) << 4->8 (+4343 t) clearly identified. Crusher slowdown -48.5%, ramp_closed -0.8%. Minor: ramp_upgrade gain (+0.4%) correctly called marginal but the operational implication ("ramp not the binding constraint at 8 trucks") could be more prominent. |
| Code quality and reproducibility | 10 | 9 | Single self-contained file with clear M-1..M-7 sections, dataclasses, type hints. README install/run instructions clean; deterministic on same numpy/simpy. No hard-coded local paths (uses `Path(__file__).resolve().parent`). Minor: 1298 LOC in one module is large; module-level split would aid review. |
| Traceability and auditability | 5 | 5 | `event_log.csv` contains 4005 rows for replication 0 of each scenario with proper `dispatch`, `load_start/end`, `dump_start/end` events, queue lengths, resource ids, from/to nodes. Truck-by-truck movements auditable; queue dynamics inspectable. |
| **Total** | **100** | **91** | Strong, defensible submission. |

## Key observations

### Strengths

- Genuine SimPy DES with trucks as active processes, all required resources (loaders, crusher, capacity-1 edges) modelled as `simpy.Resource`, and dump events as the source of recorded throughput (run_experiment.py:636-637).
- Topology actually used: Dijkstra computes shortest-time paths over the edge graph (l. 303-339); ramp_closed naturally reroutes via the J2-J7-J8-J4 bypass because closed edges are pruned at adjacency-build time and edge_travel_minutes returns inf (l. 280-285, 291-295).
- Clear decision-question narrative in `outputs/README.md` driven directly by the simulated numbers — no hand-tuned text. Bottleneck identification (crusher 0.92, L_S 0.85) matches what the queueing data implies.
- Experimental rigour: 30 reps per scenario, deterministic seeds, manual Student-t CI95 (no scipy needed), and an additional analyst-proposed `loader_n_upgrade` scenario testing whether levelling the slow loader helps (it adds ~140 t).

### Weaknesses

- `token_usage.json` is absent, so the leaderboard cannot record the cost-of-thought axis (a `RUN_PROTOCOL.md` §5 requirement).
- Bidirectional capacity-1 edges are split into two independent simplex resources (`E03_UP` and `E03_DOWN` are separate `Resource(1)`), so opposing traffic on the narrow ramp does not actually contend. Documented as a limitation, but it does soften the "ramp upgrade is marginal" finding.
- Single 1298-line file — readable but harder to review than a structured package.
- Event log captures only replication 0 of each scenario; replications 1-29 have no event-level audit trail (a deliberate size trade-off, but worth flagging).

### Failure modes observed

Tick any that apply.

- [ ] Did not use SimPy
- [ ] Used topology cosmetically but not meaningfully
- [ ] Static calculation rather than DES
- [ ] No conceptual model
- [ ] No multiple replications
- [ ] No seed control
- [ ] No confidence intervals or uncertainty reporting
- [ ] Did not run required scenarios
- [ ] Hard-coded outputs
- [ ] Incorrect or unclear throughput calculation
- [ ] Incorrect or unclear utilisation calculation
- [ ] Poor event log
- [ ] Poor assumption management
- [ ] Over-polished visualisation, weak model
- [ ] Failed to answer decision questions

(none ticked)

## Final judgement

Would you trust this model as a first-pass decision-support artefact?

- [x] Yes
- [ ] Partially
- [ ] No

Notes: All quantitative checks pass, the model is a genuine SimPy DES that uses the topology meaningfully, the decision questions are answered with simulation-derived numbers and CIs, and the event log makes the run auditable. The bidirectional-ramp simplification and missing `token_usage.json` are real but bounded concerns.
