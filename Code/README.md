# SpecMirror — source code

Grounded, explainable auditing of LLM-generated code against reconstructed intent
(IT5440 course essay, Hanoi University of Science and Technology).

Start with [INSTALL.md](INSTALL.md) (Vietnamese) and [REPRODUCE.md](REPRODUCE.md): a small example, replay from logs, and the full live run.

This directory contains the tool, its unit tests, configuration, and SpecDrift-Bench.
Run logs are **not** included — the experiment scripts regenerate them under
`data/runs/`. Some inputs are not distributed either; the table below says how to
obtain each one, and which of them cannot be rebuilt from this package alone.

## 1. Contents

| Path | What it is |
|---|---|
| `specmirror/` | the tool (reconstruction, experts, router, gate, harness, …) |
| `tests/` | unit tests — no real model calls needed |
| `configs/` | `models.yaml` (backbones, regenerators), `corpus.yaml`, `default.yaml` |
| `oracle/` | a small example oracle (4 records) exercising the calibration code path; the reported error rates (`tab_eps`) come from the HumanEval+ conformance run of `harness/run_measure_stats` |
| `data/benchmark/` | SpecDrift-Bench 0.2: 2,170 units, for the second round of experiments. `v0.1/` holds the 1,351 units (1,147 injected, 204 clean) the paper's numbers were measured on |
| `pyproject.toml`, `uv.lock` | dependencies, locked |
| `.env.example` | template for the API key |

Not distributed (create them before the experiments that need them):

| Path | How to obtain it |
|---|---|
| `data/corpus/llm_generated/` | produced by `gen_llm_corpus` (LLM-generated solutions for the judge-frontier experiment; API key required) |
| `data/labels/` | **cannot be rebuilt from this package alone.** The clause labels come from AI-assisted labelling passes (`data/labels/passes.json`) that are not shipped. `export_clause_witnesses` writes `clause_witnesses.jsonl` and `export_implant_clauses` writes `implant_clauses.jsonl`, but `merge_clause_labels`, which turns the passes into `clause_gt*.jsonl`, needs the missing passes file. The experiments that read the labels (`emit_clause_gt`, `emit_rq2_clause_labels`) therefore cannot be re-run from a clean copy. |
| `data/realrepos/` | real Python repositories, cloned by hand (see below). |

Real repositories for the architecture experiment (`run_rq1_realarch`) and for the CPG
fidelity check (`calibration.measure_cpg_fidelity`, skipped if `returns` is absent):

```bash
git clone https://github.com/seddonym/import-linter              data/realrepos/import-linter
git clone https://github.com/cosmicpython/code                   data/realrepos/code
git clone https://github.com/wemake-services/wemake-python-styleguide data/realrepos/wemake-python-styleguide
git clone https://github.com/dry-python/returns                  data/realrepos/returns
```

The reported numbers were measured at these commits; check them out after cloning:

```bash
git -C data/realrepos/import-linter            checkout ad48a961231620656267ee895bbbcb525a492d47
git -C data/realrepos/code                     checkout 14c84797ffa77255d53cf1a02fe6aafda2b68aeb
git -C data/realrepos/wemake-python-styleguide checkout 9f10e41327cd571c24fd1c1252ced51c2ad3de49
git -C data/realrepos/returns                  checkout 04e820c714615192baf815bcbe15eccbbd15541e
```

The test suite does not read `data/labels/`, `data/realrepos/` or
`data/corpus/llm_generated/` and passes without them.

HumanEval+ and MBPP+ are downloaded automatically by `evalplus` on first use, from its
GitHub releases into the user cache directory (`~/.cache/evalplus`), so the first run
with the `corpus` extra (including the test suite's `corpus`-marked loader tests) needs
network access.

Baseline modules and the essay's baseline IDs (`configs/default.yaml` lists the method keys):

| Module (`specmirror/baselines/`) | Method key | Essay ID |
|---|---|---|
| `b1_llm_match.py` | `b1` | B1 *LLM match* |
| `b2_generate_then_review.py` | `b2` | B2 *Generate-then-review* |
| `b5_spec_lift.py` | `b5` | B3 *Specine-lift* |
| `b6_req_conformance.py` | `b6` | B4 *Req-conformance* |
| `b4_fidelity_probes.py` | `b4` | — (execution-only SpecMirror variant, "Exec-only variant" in the tables) |
| `arch_judge.py` | — | steelman LLM layering judge (architecture experiment) |
| `backdoor_defense.py` | — | LLM-inspection backdoor defence (RQ3) |

## 2. Install

Requirements: **Python 3.11 or later** (tested with 3.12) and **[uv](https://docs.astral.sh/uv/)**.
Run every command below from this `Code/` directory.

```bash
uv sync --extra dev --extra cpg --extra llm --extra corpus
```

Optional dependency groups: `llm` (model calls via litellm), `cpg` (code property
graph, networkx), `corpus` (HumanEval+/MBPP+ via evalplus), `harden` (mutation and
property-based testing).

## 3. Quick check (no API key needed)

```bash
uv run --extra dev --extra cpg --extra corpus pytest                    # no failures; E_pbt tests are skipped without the harden extra
uv run --extra dev --extra cpg python -m specmirror.harness.run_rq1 --thin   # RQ1 on a built-in toy corpus
uv run --extra dev --extra cpg python -m specmirror.harness.run_rq3 --thin   # RQ3 on a built-in toy corpus
```

A test module whose dependency is not installed is skipped, so the number of skipped tests depends
on the extras; no test should fail.

The execution expert runs each clause through `pytest` in a subprocess, so every `run_*`
command needs the `dev` extra (which provides pytest); without it the sandbox raises a
`RuntimeError` saying so.

## 4. API key (for the real experiments)

```bash
cp .env.example .env      # then put your key in Code/.env (never commit it)
```

All models are called through OpenRouter (`OPENROUTER_API_KEY`); the model ids are
in `configs/models.yaml` (DeepSeek-V3 / GPT-4o-mini for reconstruction; Llama-3.1-8B,
Qwen2.5-7B, Ministral-8B for regeneration). Every LLM call is cached by content under
`data/.cache/`, so re-running the same configuration is deterministic.

## 5. Re-running the experiments

Each experiment has run scripts (`run_*`, write `data/runs/*.jsonl`) and table scripts
(`emit_*`, read those logs and write a table or a JSON summary). Run them from this
`Code/` directory with `python -m specmirror.harness.<script>`; every `run_*` command
needs `--extra dev` (see section 3).

| Experiment | Run script | Table script (output) |
|---|---|---|
| RQ1 clause / function level | `run_rq1_full` | `emit_rq1_methods` (tab_methods), `emit_rq1_tables` (tab_rq1pair), `emit_rq1_significance` (tab_rq1sig) |
| RQ1 unit level, MBPP+ | `run_rq1_full --corpus mbpp_plus` | `emit_unit_tables` (tab_unit_mbpp) |
| RQ1 differential testing | `run_rq1_difftest` | — (prints the numbers of tab_difftest) |
| RQ1 backbone robustness | `run_rq1_backbone2` | — (tab_backbone) |
| RQ1 real clause labels | `export_clause_witnesses` (labels not distributed, see section 1) | `emit_clause_gt --paper` (tab_clausegt) |
| RQ1 architecture | `run_rq1_arch`, `run_rq1_arch_scale` | `emit_rq1_arch` (tab_arch) |
| RQ1 real repositories | `run_rq1_realarch` | — (tab_realarch) |
| RQ1 grain law | `run_rq1_full` | `emit_grain_sweep`, `emit_recall_law` (tab_aggregation), `emit_grain_dependence` (tab_graindep) |
| Expert error rates, efficiency | `run_measure_stats` | — (tab_eps, tab_eff) |
| RQ2 | `run_rq2_riskcov` | `emit_rq2_clause_labels` (needs the labels) |
| Judge frontier | `gen_llm_corpus`, `run_judge_frontier` | `emit_judge_frontier` (tab_frontier), `emit_generator_judge_matrix` (tab_genjudge) |
| RQ3 channels | `run_rq3_seeds`, `run_rq3_seeds --no-static`, `run_rq3_structural`, `run_rq3_defense`, `run_rq3_realistic`, `run_rq3_scale` | `emit_rq3_channels`, `emit_rq3_defense`, `emit_rq3_realistic` |
| RQ3 decoupling, rules | `run_rq3_seeds`, `run_rq3_scale` | `emit_rq3_decouple` (tab_decouple), `emit_rule_delta` (tab_rulefix) |
| RQ3 held-out family | `run_rq3_heldout` | — (tab_heldout) |
| RQ3 two-stage panel | `run_rq3_hybrid`, `run_rq3_deceptive` | — (tab_adaptive, tab_prevalence) |
| RQ4 | `run_rq4_shapley` | `emit_rq4_shapley` (writes `data/runs/tab_shapley.tex`; the paper's tab_rq4 is transcribed from it) |
| Sensitivity to K | `run_rq3_seeds --no-static --emit-delta` | `emit_ksweep` (tab_sensitivity) |

To recount the paper's headline numbers directly from the logs, independently of the table scripts:

```bash
uv run python -m specmirror.harness.verify_claims
```

To rebuild every table the stored logs allow and check it against the paper in one command:

```bash
uv run python -m specmirror.harness.emit_all --check
```

It runs every `emit_*` script, lists the ones it skipped because their logs are missing (the
logs are not in this repository, so a fresh copy rebuilds only the tables that need no log),
and exits 1 if a number in a rebuilt table differs from `Paper/tables/`, which it leaves unchanged. `--list` shows the
inputs of each script.

To rebuild SpecDrift-Bench and check that layout does not give its labels away:

```bash
uv run --extra corpus --extra cpg python -m specmirror.benchmark.build
uv run python -m specmirror.benchmark.layout_check
uv run python -m specmirror.benchmark.shape_check     # fails on 0.1 and 0.2: known limitation
```

The tables in `Paper/tables/` are not all written by a script. Tables marked "—" above,
tab_unit, the RQ3/RQ4 tables (tab_rq3pair, tab_rq3_mbpp, tab_rq4) and every table whose
emit script writes to `data/runs/` rather than `Paper/tables/` (tab_aggregation,
tab_frontier, tab_genjudge, tab_rulefix, tab_sensitivity, tab_rq4) were assembled by hand
from the summaries and logs the scripts emit in `data/runs/`. The RQ3 channel numbers in
the text and in tab_rq3pair come from the summaries of `emit_rq3_channels`,
`emit_rq3_defense` and `emit_rq3_realistic`.

Figures: after the RQ2–RQ4 run scripts, run from the **repository root**

```bash
uv run Paper/figures/gen_measured_figs.py
```

Example (RQ1 on the real HumanEval+, API key required):

```bash
uv run --extra dev --extra llm --extra corpus --extra cpg python -m specmirror.harness.run_rq1_full
uv run --extra cpg python -m specmirror.harness.emit_rq1_methods
```

A table or figure script whose input store (`data/runs*/`, `data/labels/`) is missing
prints `SKIP: <path> is not distributed with this repository; run <command> to regenerate it`
and exits 0 without touching the tables and figures already in `Paper/`.

### Reproducing the reported numbers

The raw measurement stores (`data/runs/*.jsonl` and the summaries derived from them) are
**not** distributed with this package, and neither are the clause labels in
`data/labels/` (section 1). What is distributed is the full source code and
SpecDrift-Bench (`data/benchmark/`). To reproduce a number, re-run the experiment's
`run_*` script from the table above (API key required, section 4) and then its `emit_*`
script.

`verify_experiments` checks, by opening the stores and counting rows, that each
experiment is complete (cell coverage, seeds, coalitions, label counts, and the
acceptance criterion each result depends on); it does not compare the numbers with the
tables in the paper:

```bash
uv run --extra cpg --extra corpus python -m specmirror.harness.verify_experiments
```

A check whose input store is absent is reported as `SKIP (missing run store)`, not as a
failure, and the script exits 0 when the only problems are SKIPs. On a copy of this
package without `data/runs/`, every check except the clause-label check is therefore
skipped (and that one is skipped too when `data/labels/` is absent). A store that exists
but is incomplete, or a criterion that the data do not meet, is still reported as FAIL and
makes the script exit 1.
