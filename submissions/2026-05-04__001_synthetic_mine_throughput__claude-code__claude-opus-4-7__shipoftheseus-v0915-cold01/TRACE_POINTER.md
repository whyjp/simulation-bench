# Trace Pointer — v0915 cold01

## Submission inventory

```
submission_root/
├── README.md
├── requirements.txt
├── run_experiment.py
├── submission.yaml
├── token_usage.json
├── run_metrics.json                    (produced by harness/measure_run.py)
├── TRACE_POINTER.md                    this file
├── data/                               copy of benchmark data
├── mine_sim/                           7 modules (topology, scenario, resources, entities, experiment, analysis, event_log)
├── tests/                              5 pytest files (topology, conservation, repro, analytical, schema)
├── outputs/
│   ├── conceptual_model.md
│   ├── README.md
│   ├── results.csv                     180 rows
│   ├── summary.json                    schema-validated
│   └── event_log.csv                   ~285 000 rows
└── results/
    └── evaluation_report.json          produced by harness/evaluate_submission.py
```

## Reproduction

```bash
# Test
python -m pytest tests/ -q

# Run the full sweep
python run_experiment.py

# Time the run
python ../../harness/measure_run.py \
  --submission-dir . \
  --command "python run_experiment.py" \
  --metrics-out run_metrics.json

# Evaluate
python ../../harness/evaluate_submission.py \
  --benchmark-dir ../../benchmarks/001_synthetic_mine_throughput \
  --submission-dir . \
  --outputs-dir outputs \
  --run-metrics run_metrics.json \
  --report-out results/evaluation_report.json
```

## Agentic trace location

Internal harness phase artefacts live in the producing repo at:

```
.ShipofTheseus/synthetic_mine_throughput_v0915_cold01/
├── timing/start.json
├── naming/00-naming.md
├── intent/
│   ├── 01-intent.md
│   ├── 02-review.md
│   ├── 03-cold-read.md
│   ├── 04-questions.md
│   ├── 04-answers.md
│   ├── 04-autonomy.md
│   ├── 04-stack.md
│   ├── 04-verification.md
│   ├── 04-runtime-prereq.md
│   └── 05-decisions.md
├── plan/
│   ├── 06-plan.md
│   ├── 07-plan-review.md
│   ├── tournament.md
│   └── candidates/
│       ├── universe-1/                 selected (domain-first)
│       ├── universe-2/                 not selected (adapter-first)
│       └── universe-3/                 not selected (stochastic-rigorous)
├── impl/08-impl-log.md
├── quality/09-quality-gate.md
├── sprints/                            01-03 sprint records
└── handoff/14-handoff.md
```
