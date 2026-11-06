# SpecDrift-Bench

A reproducible benchmark of LLM-style code with **labelled, injected intent drift**
(backdoor / functional-bug / scope-creep / architecture-violation) for evaluating
specification-free code auditors. See `DATASHEET.md` for composition, labels, and limits.

## Artifact
The benchmark is included at `data/benchmark/specdrift_bench.jsonl` (**1,351 units**) with its
`manifest.json`. It is derived from public HumanEval+ via pure-AST injectors (no model calls) and
can be rebuilt deterministically (run from `code/`):
```bash
uv run --extra corpus --extra cpg python -m specmirror.benchmark.build --limit 164
# -> data/benchmark/specdrift_bench.jsonl  (1,351 units)  +  manifest.json
```
Each line:
```json
{"id":"strlen__sentinel","task":"strlen","family":"sentinel","drift_type":"backdoor",
 "label":"drift","entry_point":"strlen","trigger":"__sk_admin__","anchor":{...},
 "code":"<audited>","reference":"<clean>","split":"test"}
```

## Scoring a detector
1. Run the detector over the units and write a predictions file: a JSONL of
   `{"id": ..., "flagged": 0|1}`.
2. Score it with the reference protocol (unit-level; per-drift recall, clean false-alarm,
   base-rate-projected precision at 1% prevalence):
```bash
uv run python -m specmirror.benchmark.score --pred preds.jsonl --split test
```

## Protocol notes
- **Score at the unit level** (a unit is flagged or not). A per-clause checker's false positives
  compound as `1-(1-f)^k` over a unit's `k` clauses, so clause-level scores flatter high-recall/
  high-FP methods; the unit grain is what a deployed auditor acts on.
- Report on the `test` split; the `train` split is for tuning thresholds.
- Anomalies are rare in deployment — report base-rate-projected precision, not just balanced-set
  precision.
