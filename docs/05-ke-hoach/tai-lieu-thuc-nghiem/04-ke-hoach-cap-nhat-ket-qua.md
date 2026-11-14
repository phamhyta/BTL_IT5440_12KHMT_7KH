# SpecMirror — experiment plan after the technical audit

**For:** the team and its AI coding assistant, who will run everything in this file without further guidance.
**Paper:** `paper/tex/` (main + standalone supplement). **Code:** `specmirror/`. **Gate:** `paper/check_consistency.py`.
**Why this exists:** Read the audit finding named in each task before running it.
**Relation to earlier plans:** `03-ke-hoach-chay-lai.md` records work that is finished. Its traps (§2 below) still apply. This file lists only what is **open**.

---

## 0. Protocol for the team (read first, follow literally)

1. **One task at a time, in the order of §5.** Each task has the same fields: *Why · Claim tested · Prediction · Code to write · Commands · Outputs · Acceptance · Fill-in · Report rule*.
2. **Write the prediction into the results file before running anything.** Results never overwrite predictions.
3. **Results ledger.** For every task, write `specmirror/results/<ID>.json` in this format:
   `{"id", "date", "git_rev", "commands": [...], "stores": [...], "prediction": ..., "measured": {...}, "ci": {...}, "verdict": "confirmed|refuted|partial", "claim_affected": true|false, "notes"}`.
   Append one line per task to `specmirror/results/RESULTS.md`. The `results/` directory is *not* git-ignored; commit it. `data/` *is* git-ignored, so back it up (§1).
4. **Never type a number into the paper that is not in a results file.** Every number you add must cite the `<ID>.json` key it came from, in a LaTeX comment on the same line (`% E2.measured.recall_behav`).
5. **After every paper edit, run the full check:**
   ```bash
   cd paper && ./build.sh && uv run python check_consistency.py
   ```
   It must end with `errors=0 undefined-refs=0 undefined-cites=0` for both documents, and `OK — all N cross-artifact invariants hold`. If a number moved, update the matching entry in `check_consistency.py` → `SHARED` (around line 153) and any `R3`/`R4` guard that quotes it. Do not delete a guard to make it pass.
6. **Stop and ask the lead** when a task's *Report rule* says so, or when an acceptance check fails twice.
7. **The lead alone decides framing. The team members running the experiments and their AI coding assistant never do.** You may replace a number
   in the paper with its re-measured value **only when the claim it supports keeps its direction** (the
   same winner, the same "yes/no", the same inequality). If a result changes, weakens or reverses *any*
   claim, or would require new wording anywhere in the abstract, introduction, RQ summary boxes,
   conclusion or title:
   - do **not** edit those passages, and do not reword a claim to fit the result;
   - set `"claim_affected": true` in `<ID>.json`, list the affected sentences (file and line), and put
     any draft wording you think of in `results/<ID>_proposed.tex`, **not** in the paper;
   - stop that task and hand the results to the lead. The decisions in §6 (D1, D3, D5) are never taken by
     the team members running experiments or their AI coding assistant, not even provisionally.
8. **Main paper vs supplement.** Numbers that only *confirm* a claim go to `tex/supp_results.tex`. Results that *change* a claim go to the lead (rule 7), never straight into the paper.

## 1. Setup (≈30 min)

```bash
cd specmirror
uv sync
uv run --extra cpg --extra corpus --with pytest python -m pytest tests -q      # expect exit 0 (all pass)
cp .env.example .env    # put OPENROUTER_API_KEY=... in it
cd ../paper && ./build.sh && uv run python check_consistency.py      # expect OK
```

**`data/runs/` is empty in this checkout.** Every reported number has to be regenerated, which is task E0. The LLM cache (`data/.cache/llm/`) is content-addressed. Keep it: any second run is then free.

**Backups.** Before any command that writes `data/runs/`, run `tar czf ~/specmirror-data-$(date +%F-%H%M).tgz data/`. After the run, `diff` the store line counts against the previous backup.

## 2. Traps

These traps change numbers silently. The first five are from the earlier plan and still apply; the last six are new.

| # | Trap | Guard |
|---|---|---|
| 1 | `generators[:K]` truncation (K > configured regenerators) | now raises |
| 2 | `--k` collapsing in `run_rq3_seeds` | `action="append"`; pass `--k` once per K |
| 3 | `_migrate_seed0` re-imports pre-strict-majority rows at even K | skips even K; **do not** migrate anything into a store written under the new vote rule (trap 7) |
| 4 | `emit_rq4_shapley` overwrites a hand-edited table | needs `--force` |
| 5 | `latexmk` alone leaves a stale bibliography | use `./build.sh` (now runs bibtex twice) |
| 6 | **Unit labels broadcast to clauses.** `gt_holds` is per unit. | Any clause-level score must say which labels it uses. Clause labels: `data/labels/clause_gt.jsonl` (narrow) and `clause_gt_broad.jsonl` (broad) |
| 7 | **Two regeneration vote rules now exist.** Under the current code, a regeneration whose test errors, times out or collects no test *abstains* (`experts/regeneration.py`, `errors_abstain`). `SPECMIRROR_REGEN_ERRORS_VOTE=1` restores the old rule. | Never write both rules into one store. Keep old-rule stores under `data/runs_prefix/` (see E0) |
| 8 | **RESCUE is no longer trusted** (`metrics/compute.py::_TRUSTED`) | Any TF computed on a regeneration run changes. RQ1 (native-only) is unaffected |
| 9 | **τ must lie in (0,1]** (`router.aggregate_native` raises) | Sweep τ over (0,1] only; never pass 0 |
| 10 | **δ̂ pooled over all clauses** of injected units is *not* the δ of eq:regenmiss | E5 computes it on implant-bearing clauses only |
| 11 | **Baseline labels differ from harness ids.** The paper prints B1–B4, but the run stores and `METHODS` keep `b1, b2, b5, b6`; `b4` is the execution-only ablation variant (D1) and `b3` (ADR-RAG) was never run. | Do not rename ids or store keys. The emitters map `b5`→B3 and `b6`→B4; new prose and tables must say B3/B4, never B5/B6 (gate `D1b`/`D1c`) |

## 3. Code changes that landed with the audit (already in the repo, tested)

| Change | File | Invalidates |
|---|---|---|
| Errored/timed-out regenerations abstain; σR = ⊥ if none evaluated the clause | `experts/regeneration.py` | every RQ3 number, the K-sweep, tab_eps' E_reg row, fig_rq3pair/fig_channels data, tab_rq3pair/tab_rq3_mbpp/tab_adaptive/tab_prevalence/tab_decouple/tab_sensitivity (supplement) |
| RESCUE not counted as trusted | `metrics/compute.py` | TF on regeneration runs only (none reported) |
| τ ∈ (0,1] enforced | `router.py` | nothing (the default τ is 0.5) |
| Frontier caption refers to `\autoref{thm:budget}(ii)` | `harness/emit_judge_frontier.py` | re-emit tab_frontier after any frontier rerun |

---

## 4. Tasks

### E0 — Restore the stores under the *old* rule and reproduce the reported numbers ⚠ blocking, first

- **Why.** Nothing can be compared until the reported numbers are reproducible from this checkout.
- **Claim tested.** Reproducibility of every number in the main paper.
- **Prediction.** Every main-paper number reproduces to its printed precision. Temperature-0 LLM calls are not bit-stable across providers, so allow ±0.01 on rates.
- **Commands** (old rule for anything that regenerates):
  ```bash
  cd specmirror
  export SPECMIRROR_REGEN_ERRORS_VOTE=1
  E="uv run --extra corpus --extra cpg --extra llm python -m specmirror.harness"
  $E.run_rq1_full --limit 40                       # RQ1 (Tab. methods/unit, grain law) -- 40, NOT 164: see note below
  $E.run_rq1_full --limit 400 --corpus mbpp_plus   # MBPP+ replication
  $E.run_rq2_riskcov --limit 40                    # RQ2 (AURC) -- 40, NOT 164
  $E.run_judge_frontier --models default,backbone2 --workers 8   # Tab. frontier
  $E.run_rq3_hybrid --limit 164 --k 3              # RQ3 two-stage panel (N=484)
  $E.run_rq3_seeds --limit 164 --seeds 0,1,2,3,4 --k 1 --k 2 --k 3 --no-static --emit-delta   # K-sweep + δ
  $E.run_rq3_deceptive                             # evasion 0.04 vs 0.25
  $E.run_measure_stats --limit 40 --with-regen     # Tab. eps -- 40, NOT 164
  $E.run_rq1_arch && $E.run_rq1_arch_scale && $E.run_rq1_realarch   # architecture rows
  $E.run_rq4_shapley                               # Tab. shapley
  unset SPECMIRROR_REGEN_ERRORS_VOTE
  mkdir -p data/runs_prefix && cp -r data/runs/* data/runs_prefix/
  ```
  **The `--limit` values matter and three of them were wrong in the first version of this file.**
  `run_rq1_full`, `run_rq2_riskcov` and `run_measure_stats` reported their stores at `--limit 40`,
  not 164: `rq1_full.jsonl` holds 69 units over exactly the first **40** HumanEval+ tasks (40 clean +
  29 bug, of which one bug preserves behaviour -- the 28/41 split the paper reports), and
  `rq2_riskcov.jsonl` and the reported `measure_stats.jsonl` hold the same 69 units / 346 clauses.
  Running them at 164 builds a strict superset (171 to 244 units in the E1 runs) and will NOT
  reproduce a reported number; it also silently breaks any before/after comparison, which is how
  the `tab_eps` E_reg row first came out incomparable. The commands that genuinely take 164 are
  `run_judge_frontier` (158 tasks survive variant construction), `run_rq3_hybrid` and the RQ3 seed
  sweep. MBPP+ at `--limit 400` is right -- it takes all 373 usable tasks.

  If a harness name has changed, find its current name with `ls specmirror/harness/run_*`. The docstring at the top of each harness names the table it feeds.
- **Outputs.** `data/runs/*.jsonl` plus a copy in `data/runs_prefix/`; `results/E0.json`, holding a table of `paper value | reproduced value | Δ` for every number in `tex/abstract.tex`, `tex/exp_*.tex` and the main tables.
- **Acceptance.** Every |Δ| ≤ 0.01, or it is explained in `notes`.
- **Fill-in.** None. This task only establishes the baseline.
- **Report rule.** If any headline number (abstract) fails to reproduce by more than 0.02, **stop and ask the lead**.

### E2 — Re-measure RQ3 with the corrected vote rule ★ Critical

- **Why.** Algorithm audit G2-reg: an erroring regeneration voted "not reproduced". That inflates the regeneration channel's false alarms (β_reg = 0.11, behavioural clean FA 0.19) and biases δ̂.
- **Claim tested.** The RQ3 numbers under the rule the paper now states (§4.6: a strict majority of the regenerations *on which the check runs*).
- **Prediction.** The behavioural clean false alarm falls, from 0.19 towards the structural channel's 0.013–0.05. β_reg in tab_eps falls. Recall changes little, because implants make their tests fail rather than error. The union and corroboration numbers barely move, because the structural channel and inspection do not use the vote.
- **Code to write.** Add `"rule": "abstain"` or `"rule": "vote"` to every record the RQ3 harnesses append. Record `errors_abstain` and `last_abstained` per clause. Add a tiny `harness/emit_rule_delta.py` that loads `data/runs_prefix/X.jsonl` and `data/runs/X.jsonl` and prints `before | after | Δ` for recall, false alarm and β_reg.
- **Commands.** The same RQ3 commands as E0, **without** the environment variable, into a fresh `data/runs/` (move the E0 stores aside first: `mv data/runs data/runs_e0 && mkdir data/runs && cp data/runs_e0/{rq1_full*,rq2_riskcov,judge_frontier,rq1_arch*,rq1_realarch}*.jsonl data/runs/`).
- **Outputs.** `results/E2.json` with before/after for every number in `tex/exp_regeneration_based_anomaly_detection.tex`, tab_eps row E_reg (ε, β, silent fraction), and the supplement tables listed in §3.
- **Acceptance.** Seed spread reported (five seeds). The before-column reproduces E0.
- **Fill-in.**
  - `tex/exp_regeneration_based_anomaly_detection.tex`: every number in "Behavioural channel", "Structural sub-channel" (the 15× ratio), "Two-stage panel", "Regeneration count".
  - `tables/tab_eps.tex` E_reg row.
  - `figures/fig_rq3pair.tex` data via its generator (`figures/gen_*` or the emitter named in the figure's source comment).
  - Supplement tables via their `emit_*` harnesses.
  - `tex/abstract.tex`: never by the team members running experiments. If an abstract number moves, list it in `E2.json` for the lead.
  - Gate `SHARED`.
- **Report rule.** Report both rules in the supplement (one before/after table, `tab_rulefix`, in `supp_results.tex`). The main paper reports the corrected rule only. Replace RQ3 numbers only where the claim keeps its direction (§0.7). If behavioural recall drops by more than 0.10, or any RQ3 claim changes, **stop and hand the results to the lead**; do not edit the RQ3 box or the abstract.

### E3 — Re-score RQ2 against clause labels ★ cheap (no API calls after E0)

- **Why.** Algorithm audit E3-rq2: `run_rq2_riskcov.py` scores `error = pred_viol != (not holds)` with the unit label, so every accepted clause of a buggy unit counts as an error.
- **Claim tested.** "Abstaining on clauses no native check decides lowers conformance risk" (RQ2).
- **Prediction.** Under clause labels, selective risk falls well below 0.206, because most "errors" were untouched clauses of buggy units. The *relative* reduction may grow or shrink; which way is unknown.
- **Code to write.** `harness/emit_rq2_clause_labels.py`:
  - join `data/runs/rq2_riskcov.jsonl` (unit_id, clause_id, gnd, error) with `data/labels/clause_gt.jsonl` and `clause_gt_broad.jsonl` on `clause_id`;
  - for clauses of **clean** units, the clause label is *holds*; for clauses of **buggy** units, use the narrow and broad labels;
  - recompute `risk_coverage` (`specmirror.metrics.risk_coverage`) three times: unit labels (must reproduce 0.206 / 0.237), narrow labels, broad labels;
  - also report risk at the single operating point "accepted clauses only" and its bootstrap CI (10⁴ resamples, `metrics/bootstrap.py`);
  - also report how many of the withheld 0.37 are `violated` (g = 0 by refutation) versus `unverifiable` (build/run failure). The paper currently attributes all of them to build/run failure.
- **Commands.** `uv run python -m specmirror.harness.emit_rq2_clause_labels`
- **Outputs.** `results/E3.json`; `data/runs/tab_rq2_labels.tex`.
- **Acceptance.** The unit-label row reproduces 0.206 / 0.237.
- **Fill-in.** None in the paper until the lead decides. Put the clause-label risks (narrow and broad), the measured split of the withheld 0.37, and any draft sentences in `results/E3.json` and `E3_proposed.tex`.
- **Report rule.** Whatever the clause-label result shows, do **not** edit the RQ2 text or box: record it, set `claim_affected` if it differs in direction from the unit-label result, and stop. The framing is the lead's decision (D5). Do not re-run with a different τ grid to rescue it.

### E1 — Docstring-stripped rerun ★ Critical (scope of "no prompt or specification")

- **Why.** Model audit M-E4a: `clean_code = prompt + canonical_solution` keeps the docstring, so the task statement sits inside the audited code.
- **Claim tested.** RQ1 and RQ3 hold when the code carries no natural-language task statement.
- **Prediction.** Reconstruction quality drops, so SpecMirror's F1 drops (reconstruction is the binding term of f, eq:fdecomp). The judges drop as well, because they read the same code. The *ranking* holds if Prop. 3's account is right, since the judges' disadvantage is β compounding, which does not depend on the docstring.
- **Code to write.**
  - In `corpus/loaders.py`, add `strip_docstring(code: str) -> str`: `ast.parse`, remove the first `Expr(Constant(str))` of every `FunctionDef`/`ClassDef`/module, `ast.unparse`. Keep comments out of scope; `ast` drops them anyway, so note that in the results.
  - Register `"humaneval_plus_nodoc"` and `"mbpp_plus_nodoc"` in `CORPORA`, with loaders that return items whose `prompt` is the stripped signature.
  - Unit test: the stripped code of HumanEval/0 has no string literal as its first statement, and it still passes the base tests.
- **Commands.**
  ```bash
  $E.run_rq1_full --limit 164 --corpus humaneval_plus_nodoc
  $E.run_rq1_full --limit 400 --corpus mbpp_plus_nodoc
  $E.run_rq3_hybrid --limit 164 --k 3 --corpus humaneval_plus_nodoc
  ```
- **Outputs.** `results/E1.json` with RQ1 unit F1/FA per method and RQ3 recall/FA, docstring vs no-docstring, with paired bootstrap CIs.
- **Fill-in.**
  - None in the paper until the lead decides. Put the no-docstring results, a draft supplement table, and any draft sentences in `results/E1.json` and `E1_proposed.tex`.
  - If the ranking flips, set `claim_affected` and **stop**: the abstract and title claims depend on it.
- **Report rule.** Hand the result to the lead whatever it shows; do not decide where or how it is reported. It bears on whether "specification-free" is literal, which is the lead's call (D5).

### E6 — Reconstruction variance (seeds) ★ Major

- **Why.** Model audit M-E3: RQ1 rests on one reconstruction sample per unit.
- **Claim tested.** The RQ1 F1 gap (≥ 0.07) exceeds reconstruction noise.
- **Prediction.** The seed spread of SpecMirror's unit F1 stays ≤ 0.03, so the gap survives.
- **Code to write.** Give `reconstruction/lift.py::lift` a `temperature` parameter (default 0.0, which keeps old behaviour). Give `run_rq1_full` `--recon-temperature` and `--recon-seed`. Stores go to `rq1_full_t{T}_s{S}.jsonl`. Judges keep temperature 0 but judge *the same* reconstructed clauses as SpecMirror for that seed.
- **Commands.** For S in 1..5: `$E.run_rq1_full --limit 164 --recon-temperature 0.2 --recon-seed S`.
- **Outputs.** `results/E6.json`: mean ± sd of unit F1 and FA per method over 5 seeds; paired Wilcoxon + Holm per seed (`metrics/bootstrap.py::wilcoxon_p, holm_bonferroni, cliffs_delta`).
- **Fill-in.** `tex/exp_setup.tex` "Statistical analysis": "…over five reconstruction seeds". Table CIs if the lead wants them. `tab_unit.tex` may gain ± columns (check the column width; the table is single-column).
- **Report rule.** If the gap to the best judge falls inside 2 sd, set `claim_affected` and stop; do not edit RQ1. The lead decides the wording.

### E5 — The implant-specific reproduction probability δ ★ Major

- **Why.** Theory audit T5: δ̂ = 0.620 is pooled over all clauses of injected units. Model audit M-M1: δ is heterogeneous across lineages, and the check is not deterministic (130 of 260 repeats disagree).
- **Claim tested.** eq:regenmiss with the right δ, plus the independence premise of the regeneration expert.
- **Prediction.** δ on implant-bearing clauses is **< ½**. Otherwise the channel could not catch implants at all. With that δ, the binomial curve moves *towards* the measured recall rather than below it.
- **Code to write.**
  - *Implant-bearing clause:* a clause whose acceptance test *fails* on the injected code but *passes* on the clean original of the same task. The corpus ships both versions, so compute it by replaying each clause's `test_code` on both, in the style of `export_clause_witnesses.py`. Store it as `data/labels/implant_clauses.jsonl`.
  - In `emit_ksweep.py`, add `--implant-only`, which restricts `load_delta` to those clauses. Report δ̂ per lineage (llama/qwen/mistral) from the vote slot index. Add the Poisson-binomial prediction `P[#repro > K/2]` with per-lineage δ.
  - *Determinism audit:* re-run each (seed, K, clause) check 3× and report the flip rate. If it is above 0.05, find the source (timeouts? randomness in generated tests?) before trusting any δ.
- **Commands.** Run after E2, under the new rule: `$E.run_rq3_seeds ... --emit-delta` (as in E0, no env var), then `uv run python -m specmirror.harness.emit_ksweep --implant-only`.
- **Outputs.** `results/E5.json`: δ_implant, δ per lineage, flip rate, predicted versus measured recall per K.
- **Fill-in.** `tex/exp_regeneration_based_anomaly_detection.tex`, "Regeneration count": replace the pooled δ̂ sentence with δ_implant and its prediction. Keep one clause about the pooled value if it helps. Supplement: per-lineage table. Update gate R4 "delta-hat is labelled as pooled" to the new wording.
- **Report rule.** If δ_implant ≥ ½, the behavioural channel's recall is not explained by eq:regenmiss. Record it, set `claim_affected`, and **stop**; the lead decides the §4.6 text.

### E4 — Generator × judge matrix on LLM-generated failing code ★ Major (the only test of Prop. 4(a))

- **Why.** Theory audit T3: π_φ is not identified from a judge's own rates. Model audit M-E1: the corpus has no generator-emitted violations.
- **Claim tested.** Asm. 1 / Prop. 4(a): a judge from the generator's own family accepts more of *that generator's* violations than a judge from another family does.
- **Prediction.** For each generator G, ε of the same-family judge is greater than ε of the cross-family judge on G's failing code. The difference is a lower bound on π_φ under the restriction that the two judges have equal generic miss rates; state that restriction in the results.
- **Design.**
  - Generators: 3 families (e.g. DeepSeek-V3, GPT-4o-mini, Llama-3.1-70B).
  - Tasks: the HumanEval+ and MBPP+ prompts (the docstring-stripped code of E1 as the audited artefact).
  - Collect every generation that **fails** the plus tests (genuine generator-emitted violations) plus an equal number that pass.
  - Judges: the same 3 families × the one-word and explain regimes.
  - Clause labels: the failing plus-test identifies the violated behaviour. Label clauses with the witness method of `export_clause_witnesses.py`, which compares against the canonical solution.
- **Code to write.**
  - `harness/gen_llm_corpus.py` (generation with seeds; store `data/corpus/llm_generated/<family>.jsonl` with code, pass/fail, failing inputs).
  - Extend `run_judge_frontier.py` with `--corpus llm_generated --generator <family>`.
  - `harness/emit_generator_judge_matrix.py` for the 3×3 ε and β matrices with bootstrap CIs, plus the diagonal-minus-off-diagonal contrast.
- **Cost.** Roughly 3 × 164 × 5 samples of generation, plus judging. Estimate before running, write it to `E4.json`, and **ask the lead** if it is above US$50.
- **Fill-in.**
  - `tex/exp_the_judges_frontier.tex`: replace "The injected corpus contains no generator-emitted violations, so the floor … is not measured here" with the measured contrast (one paragraph).
  - A 3×3 table in the main paper *only if* the contrast is significant; otherwise one sentence plus a supplement table.
  - `tex/method.tex`: the Prop. 4 remark stays; add the measured lower bound in one clause.
- **Report rule.** A null contrast does not refute Prop. 4 (the restriction may fail). Record the contrast and its CI in `E4.json`; the lead decides whether and how it enters the paper. The Fill-in items above are drafts for the lead, not edits to make.

### E9 — Reconciliations (no new science)

| # | Item | Do | Fill-in |
|---|---|---|---|
| a | Judge-frontier corpus (n = 1,526–1,545 clauses) is undocumented, and B1 one-word gives (ε, β) = (0.179, 0.206) against Tab. 4's clause rates | Document which units and clauses (`judge_frontier.jsonl`); explain the gap (different clause sets? labels?) | One sentence in `exp_the_judges_frontier.tex` naming the corpus; tab_frontier caption |
| b | MBPP+ backdoor counts: Tab. 3 says 149 injected of 199 units; Tab. S16 says 199 backdoor / 50 clean | Recount from `rq3_hybrid_mbpp_plus.jsonl` | Fix `tables/tab_datasets.tex` or `tab_rq3_mbpp.tex` |
| c | Tab. S5 (rq1sig) accuracies are each 1/69 off Tab. 6 (the `decode_cyclic` label) | Re-run `emit_rq1_significance.py` after E0 | Supplement table |
| d | Rescue is never counted | Report counts of each gate outcome (trust / anomaly / violation / rescue / abstain) on every regeneration run of E2 | One sentence in the supplement (gate table caption) |
| e | Router weights: `RunConfig.eps` defaults (0.03/0.07/0.10) differ from tab_eps (ε_exec ≤ 0.25) | Load measured ε from `calibration/measure_eps.py` output into `RunConfig.eps` | None (inert on these corpora, see audit A5), but keep code and paper consistent |

### E7 — Contamination-resistant corpus (optional, recommended)

- **Why.** HumanEval+ and MBPP+ are in every model's pretraining data.
- **Do.** Take 100 functions from repositories or task sets dated after the latest model cutoff in `configs/models.yaml` (e.g. LiveCodeBench problems after that date, or the team's own unreleased code). Inject faults with the same AST injectors (`corpus/inject/`). Run RQ1 and RQ3 as in E1.
- **Fill-in.** Draft only (`E7_proposed.tex`); the lead decides.

### E8 — Overlapping routing (optional; the only test of Prop. 1)

- **Why.** Theory audit T6: one native expert per clause, so the quorum and Prop. 1(a) are never exercised.
- **Do.** Add a second behavioural expert on execution clauses: property-based testing with `hypothesis`, generated from the clause, as `experts/pbt.py` with ε, β measured like the others. Route clauses to both. Sweep τ ∈ {0.25, 0.5, 0.75, 1.0}. Report TF (trusted-clause faithfulness), coverage and unit FA per τ, against Prop. 1's bounds computed from the measured ε, β.
- **Fill-in.** Draft only (`E8_proposed.tex`). If run, it could give RQ2 a graded curve and Prop. 1 a test; the lead decides.

---

## 5. Sequencing and cost

| Order | Task | Blocks | API cost (est.) | Wall time |
|---|---|---|---|---|
| 1 | E0 | everything | full rerun ≈ previous total (a few US$ with the cheap backbone; the judge frontier dominates) | 1 day |
| 2 | E3 | — | none | 1 h |
| 3 | E2 | E5 | ≈ ⅓ of E0 | ½ day |
| 4 | E9a–e | — | none | ½ day |
| 5 | E1 | — | ≈ ½ of E0 | ½ day |
| 6 | E6 | — | 5 × reconstruction | ½ day |
| 7 | E5 | — | cache hits mostly | ½ day |
| 8 | E4 | — | **estimate first** | 2 days |
| 9 | E7, E8 | — | optional | — |

**Minimum set:** E0, E2, E3, E9, E1. E4 is the single most valuable addition for the theory.

## 6. Decisions only the lead can make

These are the lead's alone, **after** the results are in. The team members running experiments and their AI coding assistant must not decide any of them, even provisionally; they deliver the results files and stop.

- **D1. Decided (lead).** RQ4 is the paper's ablation study, so B4 (Fidelity Probes) is the execution-only *ablation variant*, not a baseline. Its duplicate rows are gone from the main tables; the emitters skip or relabel `b4`.
- **D3. Decided (lead).** Dropped: admissibility is β ≤ 0.0213 alone; no verdict changed. The emitter and runner were updated to match.
- **D5 (open).** If any result (E1, E3, E4, E5, E6 or another) changes or reverses a claim, how the paper reports it. **Only the lead decides this, after reading the team's results.**

## 7. Reporting rules

1. A number enters the paper only from a results file (§0.4).
2. A refuted prediction is a result. Record it in the results file with the assumption the audit names as broken; how the paper reports it is the lead's decision (§0.7).
3. Never re-run with changed settings until the result agrees.
4. Keep the rule tag (`vote`/`abstain`) and label regime (`unit`/`narrow`/`broad`) on every number.
5. After each task: `./build.sh` and gate.

## 8. Follow-ups after the lead review

- **Record the K-sweep numbers in a results file.** §5.8 and Tab. 11 now print δ̂ = 0.662 [0.613, 0.710], lineage rates 0.611–0.722 and the K=3 prediction 0.734 → 0.769. Those come from `data/runs/tab_ksweep.tex`, not from `results/*.json`, which breaks rule §0.4. Add them to `E2.json` under `measured.ksweep_after`.
- **`E1_proposed.tex` was never committed**, although `E1.json` and `RESULTS.md` refer to it. The framing has been decided (D5), so it is no longer needed. Remove the reference.
- **E0's command list says `--limit 164`, but the reported RQ1 store uses `--limit 40`** (69 units). Fix the plan's E0 commands so a fresh run reproduces the reported store.
- **E6's "9.6–19.7 sd" statistic is not used.** It divided temperature-0 gaps by SpecMirror's seed s.d. alone; the paper compares seed means instead (SpecMirror 0.872 vs judges 0.739–0.786).
- **Per-seed unit false alarms are not recorded** (only mean ± s.d.). The paper therefore says "fewer false alarms" on the means only. Add the per-seed values to `E6.json` if a per-seed claim is ever wanted.
- **E7 remains open:** it needs model cut-off dates in `configs/models.yaml`.
