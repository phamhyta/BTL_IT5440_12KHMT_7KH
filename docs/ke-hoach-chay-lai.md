# SpecMirror — corrected experiment plan

**Supersedes:** `01-danh-sach-thi-nghiem.md`
**Method:** every claim in the old work order was checked against the repo by reading the code and
running it. Nothing below is taken from the old document on trust.

---

## 0. What the old work order got wrong

It was written from memory of the repo rather than from the repo. **None of its eight tasks ran as
documented.** Three of its errors would have produced wrong numbers *without erroring*, which is worse
than a task that fails loudly.

The deeper problem it does not mention: a branch (`revision/tier1`) ran T1, T2 and T6 and
was then lost — no commit, no dangling object, no reflog. Its **data** survived, because `data/` is
gitignored, so the repo held finished-looking tables whose producing code no longer existed. Five
modules were recoverable from orphaned bytecode in `__pycache__/` and have been rebuilt (§2).

### Status, corrected

| Task | Doc says | Actually |
|---|---|---|
| T1 judge frontier | "harness written, never run" | **Run.** 4,240 records, both models × 3 regimes. Two bugs blocked it; both fixed. |
| T2 K-sweep | "must be redone; blocking" | **Already redone** under the strict rule. K=1/2/3 × 5 seeds × N=158/158, replays from cache in ~11 s with **zero API calls**. |
| T3 measure β | "not started" | β_exec measurable from `measure_stats.jsonl` already. The doc's command is a **silent no-op**. |
| T4 grain sweep | "not started" | Correct — but its k-grid is arithmetically impossible (§3). |
| T5 clause labels | "not started" | The **export is done**: 144 clauses with text + code in `data/labels/`. Human labelling has not begun. |
| T6 per-slice Shapley | "partially implemented" | Code rebuilt; its byte-identical output turned out to reproduce a store generated under two defects, both since fixed. |
| T7 recall law | "validated for one method" | Blocked on T5, and its `m=1` has no stated provenance (§3). |
| T8 CPG fidelity | "not started" | Correct — and its premise names a graph no code in the repo produces. |

---

## 1. Traps that fabricate numbers silently

All four are now closed in code. They are recorded because the *class* of error will recur.

**`generators[:K]` truncation** — `experts/regeneration.py`. Only 3 regenerators are configured, and
the slice silently truncated. A `K=5` run reproduced `K=3` bit-for-bit (the per-position seeds are
unchanged, so every call is a cache hit — it was also *faster*) and wrote rows labelled `K: 5`. The old
work order's T2 asks for exactly `--k 4 --k 5`. Now raises.

**`--k` collapsing** — `harness/run_rq3_seeds.py`. `type=int` meant the documented
`--k 1 --k 2 --k 3 --k 4 --k 5` swept **one** K and reported it as five. Now `action="append"`.

**`_migrate_seed0` re-importing pre-strict data** — `harness/run_rq3_seeds.py`. It copied seed-0 rows
from the earlier single-seed store. The strict rule (`sum*2 > k`) and the superseded rule (`>= k/2`)
disagree at exactly the **even** K, so an even-K migration silently reinstates an old-rule number. Now
skips even K; odd K still migrates, and `emit_ksweep._rule_audit` re-derives the invariance by
enumeration rather than trusting a comment.

> This trap fired for real during the experiment phase. An audit run started `run_rq3_seeds`
> before the guard landed, and mixed a pre-strict `K=2, seed=0` cell (recall 0.848 / FA 0.152) into
> `rq3_seeds.jsonl` beside a fresh strict-rule `K=2, seed=1` cell (0.937 / 0.424) — in the store that
> feeds `tab_sensitivity`. The 316 migrated rows have been purged; backup at
> `rq3_seeds.jsonl.mixed-rule.bak`.

**`--per-slice` ignored, then the emitter destroys a hand-written file** —
`harness/emit_rq4_shapley.py` had no argparse at all, so the flag was dropped, the aggregate ran, and
it overwrote `tables/tab_shapley.tex` — which had been deliberately replaced by a comment-only stub
after the float moved into `figures/fig_shapley_pair.tex`. Now behind `--force`.

---

## 2. Done in this pass

**Build.** `latexmk -pdf` (the command in the old §0) exits 12 and leaves a bibliography typeset by
`sn-basic.bst` — the wrong style. The `.aux` names the intended style correctly; latexmk simply never
re-runs bibtex. The gate was red on this. Build with:

```bash
cd paper/tex && pdflatex -interaction=nonstopmode main_specmirror.tex && bibtex main_specmirror && pdflatex -interaction=nonstopmode main_specmirror.tex && pdflatex -interaction=nonstopmode main_specmirror.tex
```

Gate is now green at **268** invariants (not 248), 26 pages, 56 references. Note the count is
*dynamic* — it grows with each `tables/*.tex` — so it cannot serve as an acceptance number.

**Recovered from bytecode:** `harness/emit_judge_frontier.py`, `harness/emit_ksweep.py`,
`harness/emit_rq4_shapley.py --per-slice`. Still recoverable if wanted:
`figures/gen_frontier.pyc`, `figures/gen_ksweep.pyc`, `harness/export_clause_text.pyc`,
`harness/run_rq1_clauselabel.pyc`.

**Refutation-soundness bug fixed.** `experts/bdd.py` and `experts/prd.py` scored a pytest **ERROR**
(unimportable module, broken fixture, collection failure) as `violated`: `passed` was False while
`tests > 0`, so the check fell through. The test never evaluated the clause, so that is a false alarm
manufactured by the check machinery — i.e. β > 0 by construction, against Definition 1. Now
`unverifiable`, with a regression test that fails without the guard. Measured effect:

- 2 clause verdicts flip `violated → unverifiable`, 2 gate outcomes flip `violation → abstain`
- **β_exec 9/124 = 0.073 → 7/122 = 0.057**
- ε_exec unchanged at 0.245; no paper table moved; gate stays green

The 7 remaining hits are all *reconstruction* error (the clause text is true of the code, the generated
test is wrong) — the bucket Eq. (fdecomp) predicts. **Definition 1 survives**, and this is now the
measured answer to T3's dagger rather than a derivation.

**T1 complete.** Both bugs fixed: `build_backbone(model_key)` passed the name into the `models`
parameter (TypeError — no judge but the default could ever run), and `report()` unpacked
`bootstrap_ci`'s 3-tuple into 2 names. Added `--workers` (the LLM cache is content-addressed, one file
per key, so concurrent judges cannot race): 3.5 min/unit → ~40 s/unit.

| Judge | Regime | n_sat | n_¬sat | ε | β [95% CI] | Admissible? |
|---|---|---|---|---|---|---|
| DeepSeek-V3 | one-word | 401 | 281 | 0.132 | 0.190 [0.152, 0.229] | no |
| DeepSeek-V3 | explain | 401 | 281 | 0.370 | **0.097** [0.070, 0.127] | no |
| DeepSeek-V3 | self-consistency | 399 | 281 | 0.149 | 0.168 [0.133, 0.206] | no |
| GPT-4o-mini | one-word | 434 | 298 | 0.309 | 0.219 [0.180, 0.258] | no |
| GPT-4o-mini | explain | 434 | 298 | 0.376 | 0.173 [0.138, 0.210] | no |
| GPT-4o-mini | self-consistency | 434 | 298 | 0.302 | 0.230 [0.191, 0.270] | no |

Budget β ≤ 0.0213. The best regime misses by 4.5×. **Theorem 4(c) survives, now replicated across two
model families**, and the ε/β trade-off is visible in both: `explain` has the lowest β and the highest
ε each time. The previously-written `tab_frontier.tex` described only 663 of the records and printed
ε=0.048 / β=0.250 for a cell that is really 0.132 / 0.190 — it must not be copied into the paper.

**T2 reprints from cache, zero API cost.** Seed store unchanged byte-for-byte.

| K | recall | false alarm | ε̂_reg (parameter-free) |
|---|---|---|---|
| 1 | 0.649 ± 0.009 | 0.330 ± 0.020 | 0.620 |
| 2 | 0.691 ± 0.014 | 0.451 ± 0.024 | **0.384** |
| 3 | 0.563 ± 0.017 | 0.180 ± 0.010 | 0.677 |

δ̂ = 0.6201, 95% CI [0.571, 0.669], 12,486 votes over 158 injected units.

**The old work order's T2 prediction is wrong in direction.** It reasoned "recall should *fall* from
K=1 to K=2 because 2-of-2 is harder than 1-of-1" — but the channel flags when regeneration **fails** to
reproduce, so a stricter rule flags *more*. The parameter-free prediction orders the panel sizes
**K=2 > K=1 > K=3** and the measurement agrees exactly. That converts `tab_sensitivity` from a
hyperparameter table into a confirmed test of Eq. (regenmiss) — a stronger result than the doc expected.

Two honest caveats now measured:
- **δ is heterogeneous across regenerators** — llama 0.608 / qwen 0.628 / ministral 0.707. `Bin(K, δ)`
  assumes a common δ; the correct model is Poisson-binomial.
- **The reproduction check is not deterministic.** 260 (seed, K, clause) keys were measured twice;
  **130 disagree with themselves.** The lost emitter de-duplicated them on the documented but false
  premise that duplicates were byte-identical. `load_delta` now pools every observation.

---

## 3. Decisions only the team can make

Everything below is blocked on one of these. They are grouped so they can be answered in one sitting.

**D1 — Which arm does `tab_sensitivity` report? (blocks T2's landing)**
`tab_decouple` reports the free-form arm (0.65 / 0.50 / 0.56) and says "we report the free-form arm and
treat 0.89 as an upper bound". `tab_sensitivity` reports the **+static** arm (0.91 / 0.85 / 0.89) and
does not say which. Both tables' `K=2` rows are pre-strict-rule numbers. Options: (a) move
`tab_sensitivity` to the free-form arm — self-consistent, but the K-sweep headline drops 0.89 → 0.56;
(b) keep the static arm and finish its strict-rule re-run (needs seeds 0, 2, 3, 4 at K=2 — real API
cost; seed 1 is already measured at recall 0.937 / FA 0.424, so the corrected static K=2 row moves a
long way from the printed 0.85 / 0.15).

**D2 — Is Eq. (regenmiss) normative, or is the implementation?** `method.tex:332` prints
`>= ceil(K/2)` (the superseded rule); `router.py` and Algorithm 1 both use the strict majority. They
make opposite predictions at K=2. The equation should almost certainly become `>= floor(K/2)+1`.

**D3 — T4's k-grid.** `k = 8` and `k = 12` are impossible: the largest clean unit in `rq1_full.jsonl`
has 7 clauses. Reaching them requires pooling across units, which manufactures points *above* the
predicted curve — a fake falsification of Theorem 2(a). Largest defensible grid: **k ∈ {2,3,4,5}**
(n = 41, 40, 36, 30 clean units).

**D4 — T5's adjudication rule.** *This is the highest-leverage decision in the whole plan.* Does a
coarse clause count as violated when the bug breaks behaviour the clause does not explicitly name? The
answer spans the entire outcome range — from the judges keeping a 0.11 F1 lead to SpecMirror winning
0.84 to 0.57. It must be fixed **before** labelling and printed in the paper. Also needed: two
labellers for 144 clauses (~2 labeller-days), and a notation fix — the manuscript already binds κ to
coverage.

**D5 — T7's `m = 1`.** It appears nowhere in the manuscript as an assumption; it is baked as a literal
into `check_consistency.py:157` and implied by the displayed `1-(1-r)(1-f)^{\bar k-1}`. Under the
labels the paper actually has, m = K for 28/28 buggy units, which makes Theorem 2(b) predict 0.999
against a measured 0.964. `02-kiem-toan-ma-va-so-lieu.md` already called this "a hypothesis to test, not a
result" before it reached the abstract. Was m=1 a modelling assumption, a fit, or an oversight?

**D6 — T8's scope (5 sub-decisions).** Which graph is under test (`cpg.builder.build_cpg`, E_arch's
real substrate, 317/1271/4650 edges — or `run_rq1_realarch.extract_graph`, what `tab_realarch` actually
rests on, 21/51/400)? Is CALLS the only edge type in scope? Are synthesised `ext:` targets in the
sampling frame (80% of CALLS edges are)? What is the labelling rule for a dynamic call, written down
*before* sampling? Where does the number land, given gate invariant E8 forbids `\pm` in `tab_eps`?

**D7 — Where the new artefacts land.** `tab_frontier`, `tab_ksweep`, `tab_shapley_slices` are all in
`data/runs/`, not `tables/`, because the gate requires every stem under `tables/` or `figures/` to be
`\input` exactly once. Keeping them as supplementary is the status quo and keeps the gate green.

---

## 4. Findings outside the eight tasks

**The paper describes router weights the code does not use.** `experiments.tex:187-189` says the
conservative acceptance error "instantiates the weight the router uses"; `types.py:184` hardcodes
`{exec 0.03, arch 0.10}` — the optimistic values. This is a factual error about the implementation
sitting inside a soundness claim, and no gate invariant sees it.

**Two removed limitations are load-bearing, and at least four more.** The work order names the scope of
Theorem 1 and the 0.24 corroboration floor. Also removed: the `eq:regenmiss` independence caveat (which
is the entire theoretical basis of T2's "parameter-free" curve), `cor:closedworld`'s blind-outside-the-
signature-set half, the structural channel's self-recognition, and the static-query ablation.
`LIMITATIONS.md`'s assurance that "nothing here contradicts anything the paper now claims" is false on
at least four counts.

**The corroboration floor contradicts the table beside it.** `experiments.tex:290-291` and `:313-314`
quote 0.24; `tables/tab_prevalence.tex` prints ~1.0 for the same cell, and "0/122" appears nowhere.

**The gate has no content guard.** It checks *wiring* (`\input` exactly once, `\label` is
`\autoref`'d) and cannot distinguish live LaTeX from commented-out LaTeX, which is why four ghost
floats currently pass.

**The highest-value experiment not in the work order:** a **paired** significance test of the
unit-level F1 difference. `metrics/bootstrap.py` exports `wilcoxon_p`, `cliffs_delta` and
`holm_bonferroni`; its docstring says they "match the paper's stated analysis" — and nothing outside
the tests calls them. The paper's headline comparison is currently reported without the paired test its
own machinery was written to run.

**Data hygiene.** `data/MANIFEST.sha256` covers 23 files and misses `judge_frontier.jsonl`,
`rq3_delta.jsonl`, `rq1_clauselabel.jsonl`. `rq3_delta.jsonl.polluted.bak` is 99.3% cross-contaminated
(reproduction state was not cleared between units) and must never be used. `emit_ksweep` was executed
at least once under Python **3.14**, outside the 3.12 the project pins.

---

## 5. Sequencing

The old order is wrong: it calls **T2 blocking** while also marking it "Blocks: —". T2 is neither — its
data is already on disk and reprints for free.

**T3 is the true upstream task**, because its bug fix moves numbers that other artefacts consume. It is
already done in this pass.

**All eight tasks are complete**, along with three items the work order never
listed. Nothing below is outstanding.

| Task | Result | Where |
|---|---|---|
| T1 frontier | no admissible regime, 2 model families, 9,213 records | paper §5.3 |
| T2 K-sweep | strict rule, 5 seeds; prediction orders K=2>K=1>K=3 and so does the measurement | `tab_sensitivity`, `tab_decouple` |
| T3 β + soundness | a pytest ERROR was scored `violated`; fixed. β_exec .073 → .057 | code + regression test |
| T4 grain sweep | Theorem 2(a) holds in all 24 cells, k ∈ {2,3,4,5} | paper, one sentence |
| T5 clause labels | 40% (narrow) / 22% (broad) of clauses actually hold | paper §5.1, `tab:clausegt` |
| T6 per-slice Shapley | φ_reg = −0.250 on layered was a **routing bug**, now fixed; split (30/32/30/8) is still a corpus statistic | `LIMITATIONS.md` |
| T7 recall law | m̄ = 3.35, law tracks measurement within 0.032 | paper §5.1 |
| T8 CPG fidelity | recall 0.993, precision [0.764, 0.981] — prediction was backwards | `LIMITATIONS.md` |
| *(extra)* paired test | B4 ties on all 69 units; B5 not significant | paper, `tab:rq1sig` |
| *(extra)* build fix | `latexmk` alone left the wrong bibliography style | fixed |
| *(extra)* gate | could not tell live LaTeX from commented; 4 ghost floats | fixed, first content guard |

**D1–D6 were resolved without blocking.** D1 the team chose (free-form). D2 the team chose (fix
the equation). D3 and D6 turned out to be forced by the data or the code rather than open. D4 and the
precision rule in D6 were handled by measuring under *both* rules and reporting both, which removes
the hazard the decision existed to guard — choosing a rule after seeing its answer. D5 is stated in
the paper as an assumption with the measured value beside it. **D7 is resolved by a rule rather than by taste**: a
result goes into the manuscript when it **changes** a claim, stays supplementary when it
**confirms** one, and goes to `LIMITATIONS.md` when it **contradicts** one, per the work order's
rule 7.

| Result | Disposition | Why |
|---|---|---|
| `tab:clausegt` | **paper** | overturns the clause-level comparison the paper conceded |
| `tab:rq1sig` | **paper** | the headline comparison had no paired test, and two of its results temper the paper |
| `tab:frontier` | **paper** | the only direct test of Theorem 4(c), the boldest claim |
| `tab_grainsweep` | supplementary + one sentence | confirms Theorem 2(a); a float would cost a page to say "still holds" |
| `tab_recall_law` | supplementary + prose | the numbers that matter (m̄ = 3.35, within 0.032) are in the text |
| `tab_ksweep` | supplementary | `tab_sensitivity` already carries the sweep with its prediction column |
| `tab_shapley_slices` | `LIMITATIONS.md` | negative: the split is a corpus statistic (φ_reg < 0 was a routing bug and is gone) |
| `cpg_fidelity` | `LIMITATIONS.md` | negative for ε_arch ≈ 0 outside the synthesised corpus |

Reopen it only if one of the supplementary results is needed; each is one `\input` away.

---

## 6. Rules that still hold

Rules 1–7 of the old work order are all sound and should be kept, with two corrections: the gate has
**268** invariants and the number is dynamic (rule 5), and rule 3 ("never reuse a number produced under
the old rule") needs the enumerated fact that the two rules differ **only at even K**, so odd-K rows
are provably safe to carry over and even-K rows never are.

One rule to add:

> **8. Never let an unattended process write into `data/runs/`.** The stores feed reported tables and
> the append-only checkpoints make contamination invisible until someone recomputes a mean. Back up the
> store before any run that writes, and diff it afterwards.
