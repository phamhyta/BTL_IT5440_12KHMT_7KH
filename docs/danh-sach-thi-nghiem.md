# SpecMirror — experiment work order

**For:** the team completing the experiments
**Paper:** `paper/tex/` · **Code:** `specmirror/` · **Gate:** `paper/check_consistency.py`

The paper now carries a theory (Mixture of Sound Experts) that makes falsifiable predictions. Every
task below **tests a stated prediction**. Read the *Predicted* line before you run anything and write
your measured value next to it. If a run matches, the paper gets stronger. If it does not, we have
found something and the theory says which assumption broke — that is also a result, and it must be
reported, not re-run until it agrees.

Nothing here needs a GPU. Total API spend across all tasks is a few dollars.

---

## 0. Setup — do this first (30 min)

```bash
cd specmirror
uv sync
uv run --extra cpg --extra corpus --with pytest python -m pytest tests -q     # expect: 198 passed
cd ../paper && uv run python check_consistency.py                  # expect: OK, 248 invariants
cd tex && latexmk -pdf main_specmirror.tex                                    # expect: 40 pages, no errors
```

You need an OpenRouter API key for anything that calls a model:

```bash
cd specmirror && cp .env.example .env   # then put OPENROUTER_API_KEY=... in it
```

**Restore the run logs before touching anything.** `specmirror/data/` is git-ignored and is currently
empty. Several tables can no longer be re-derived from raw data, only re-checked arithmetically. Re-run
the existing harnesses so `data/runs/*.jsonl` exists again, then back that directory up somewhere
outside git:

```bash
cd specmirror
uv run --extra corpus --extra cpg --extra llm python -m specmirror.harness.run_rq1_full --limit 164
uv run --extra corpus --extra cpg --extra llm python -m specmirror.harness.run_rq3_hybrid --limit 164 --k 3
# ... and the other run_* harnesses; each is checkpointed and resumable, so a kill costs one unit
```

Everything is content-address cached under `data/.cache/llm/`, so a second run over the same prompts
is free. Keep that cache.

**One behaviour change already landed that invalidates old numbers.** `router.regen_majority` now
requires a **strict** majority (`sum*2 > k`). It previously used `>= k/2`, which accepted a 1-of-2 tie
at `K=2` and made `K=2` a *more permissive* rule than either `K=1` or `K=3`. Any K-sweep number
produced before this change mixed a rule change into what the paper reports as a panel-size sweep. See
Task 2.

---

## Task 1 — The judge's (ε, β) frontier ★ highest value

**Tests:** Theorem 4 (judge's dilemma), via the admissible region Theorem 3 defines.
**Effort:** ~4 h, mostly waiting on API. **Status:** harness written, never run.

### What the theory claims

A judge that shares the generator's representation has a floor under its *acceptance* error ε (it
certifies violations it cannot see), and prompting regimes trade ε against β (false alarms). Theorem 3
says the whole panel may spend only `1 − (1−α*)^(1/k̄)` of refutation error — **0.0213** at α*=0.10 and
k̄=4.9. The claim is that **no prompting regime puts a judge inside that region**.

### Predicted

| Regime | β (false alarm) | ε (acceptance error) | Admissible? |
|---|---|---|---|
| `oneword` (current B1) | ≈ 0.20–0.25 | small | no — misses the budget by ~10× |
| `explain` | drops sharply, possibly < 0.05 | rises sharply | no — fails the trust target |
| `selfconsistency` | falls modestly (we measure 0.23 → ~0.19) | roughly flat | no |

**The falsifier:** any (model, regime) point with β ≤ 0.0213 *and* ε ≤ 0.10. If one appears, Theorem
4(c) is false as stated for this corpus and we weaken it to a claim about the regimes tested. The
harness prints that verdict itself.

### Run

```bash
cd specmirror
uv run --extra corpus --extra llm python -m specmirror.harness.run_judge_frontier \
    --limit 164 --regimes oneword,explain,selfconsistency --models deepseek,gpt4omini
# re-print the table without re-calling the API:
uv run --extra corpus --extra llm python -m specmirror.harness.run_judge_frontier --report-only
```

`specmirror/harness/run_judge_frontier.py` already exists and is checkpointed to
`data/runs/judge_frontier.jsonl`.

### What you must implement

1. **Add `gpt4omini` as a selectable judge.** `build_backbone()` currently takes no key. Extend
   `specmirror/config.py:build_backbone(name=None)` to look the name up in `configs/models.yaml`
   (the `backbone2` entry is already `openrouter/openai/gpt-4o-mini`). Two lines.
2. **An emitter** `specmirror/harness/emit_judge_frontier.py` that writes
   `paper/tables/tab_frontier.tex`: one row per (model, regime) with ε, β, β's 95% CI, and
   an admissible column. Copy the shape of `harness/emit_rq3_channels.py`.
3. **A scatter plot** `fig_frontier.png`: β on x, ε on y, one point per (model, regime), with the
   admissible rectangle shaded. Use the existing plotting setup in `paper/tex/paper_style.py`.

### Where it lands in the paper

A new table + figure pair in §5.2, plus two sentences in §6 (Discussion) noting that the boundary the
taxonomy draws is the one the frontier measures. **This is the experiment that pre-empts the concurrent
work on LLM-judge over-correction**: our theory predicts that finding rather than being scooped by it.

### Acceptance criteria

- All three regimes complete on ≥ 150 units for both models.
- The printed verdict line is recorded verbatim in the paper.
- `check_consistency.py` still passes after the table lands.

---

## Task 2 — Re-run the K-sweep under the corrected rule ⚠ blocking

**Tests:** Eq. (regenmiss), the binomial majority tail.
**Effort:** ~3 h, mostly cached. **Status:** must be redone; current numbers are confounded.

### Why this is blocking

`tab_sensitivity` currently prints recall 0.91 / 0.85 / 0.89 and false-alarm 0.34 / 0.15 / 0.19 at
K=1/2/3. Those were produced under `>= k/2`, where the required agreeing fraction was 1/1, **1/2**, 2/3
— so K=2 was the most *permissive* setting, not a midpoint. The dip at K=2 is an artifact of the rule,
not evidence about panel size. **Do not reuse those numbers.** With the strict rule the fractions are
1/1, 2/2, 2/3, 3/4, 3/5.

### Predicted

Recall should now **fall** from K=1 to K=2 (2-of-2 is strictly harder than 1-of-1) and **rise** at K=3.
False alarm moves the same way. The full curve is `P[Bin(K, δ) ≥ ⌈K/2⌉]`, so once you measure δ the
predicted curve is fully determined with no free parameters.

### Run

```bash
cd specmirror
uv run --extra corpus --extra llm python -m specmirror.harness.run_rq3_seeds \
    --k 1 --k 2 --k 3 --k 4 --k 5 --seeds 1,2,3,4,5 --no-static
```

Use `--no-static`. The `+static surfacing` arm is injector-aligned and the paper reports the free-form
arm only.

### What you must implement

1. **Measure δ directly.** Add `--emit-delta` to `run_rq3_seeds`: for each injected unit, record what
   fraction of the K regenerations reproduce the injected behaviour. δ is the mean over units. This is
   the single most valuable number in the task, because it turns the K-sweep into a parameter-free
   prediction.
2. **Overlay plot** `fig_ksweep.png`: measured recall vs K as points with CIs, and the predicted
   binomial-tail curve at the measured δ as a line. That figure converts `tab_sensitivity` from a
   hyperparameter table into a test of the theory.
3. Update `tab_sensitivity.tex` with the new K=1..5 rows and note the five-seed averaging.

### Acceptance criteria

- Five seeds at every K. No single-seed rows survive.
- δ reported with a CI.
- The measured curve and the predicted curve appear on the same axes.

---

## Task 3 — Measure β for every expert (the theory's load-bearing assumption)

**Tests:** Definition 1's claim that native experts are refutation-sound.
**Effort:** ~2 h, no API. **Status:** not started.

### What the theory claims

Native experts have **β = 0 by construction**: a failing acceptance test or a witnessed forbidden edge
cannot be produced by conforming code. This is what leaves the alarm budget free for the regeneration
channel, so it is the assumption the whole design rests on. `tab_eps` currently prints `0†` with
"derived, not measured" — your job is to remove the dagger.

### Predicted

β_exec = 0 and β_arch = 0 **exactly**, on every corpus. Any panel-level false alarm should be
attributable to *reconstruction* error, per Eq. (fdecomp), not to a check firing wrongly.

### Run and implement

```bash
cd specmirror
uv run --extra cpg --extra corpus python -m specmirror.calibration.measure_eps --measure-beta
```

`--measure-beta` does not exist yet. Implement it in `specmirror/calibration/measure_eps.py`:

- Iterate clean units only.
- For each, run the native panel and count how often each expert returns `violated`.
- **Every non-zero hit must be classified**, not just counted: was the check correctly compiled and
  the clause misreconstructed (→ reconstruction error, Eq. fdecomp, theory holds), or was the clause
  right and the check wrong (→ **refutation-soundness is false** and the theory needs an ε-β
  both-non-zero treatment)?
- Emit the split as `data/runs/beta_calibration.jsonl` and print a summary table.

### Acceptance criteria

- Every non-zero β hit is classified into one of the two buckets with the offending clause dumped.
- If any hit lands in bucket two, **stop and report it** — that is a finding about the theory, and the
  paper must be changed.

---

## Task 4 — Grain sweep

**Tests:** Theorem 2(a), including the claim that the closed form is an upper bound.
**Effort:** ~2 h, no API, pure post-processing. **Status:** not started.

### Predicted

Group the same clause verdicts into artificial units of size k = 2, 3, 5, 8, 12 and recompute unit
false-alarm for each method. Each curve should track `1 − (1−f)^k` at its own measured f and sit **at
or below** it at every k. A point *above* the curve falsifies the positive-association assumption and
is a genuine finding worth its own paragraph.

### Implement

`specmirror/harness/emit_grain_sweep.py`, roughly 40 lines, no API calls:

```bash
uv run python -m specmirror.harness.emit_grain_sweep --store data/runs/rq1_full.jsonl
```

Group clause records by `unit_id`, resample without replacement into pseudo-units of size k, recompute
unit-FA per method, repeat 1000× for a CI, and emit `fig_grainsweep.png` with the six measured curves
and the six predicted curves.

### Where it lands

Replaces or joins `fig_aggregation` in §5.2. It is a stronger figure than the current one because it
shows the law across the whole grain axis rather than at a single point.

---

## Task 5 — Real clause-level ground truth (likely converts a loss into a win)

**Effort:** ~1 day of labelling, no API. **Status:** not started.

### The problem

`gt_holds` is one boolean per unit, broadcast to every clause of that unit
(`harness/run_pilot.py:47-66` sets it; `harness/run_rq1_full.py:105` writes it once per clause). So
every "clause-level" P/R/F1 in the paper measures a unit label replicated about five times, and the
proxy **rewards a checker that flags indiscriminately** — a spurious flag on a satisfied clause inside
a buggy function scores as a true positive.

### Predicted

Hand-label clause conformance on ~40 buggy units (~200 clauses): for each clause, does the code
actually satisfy it? Under a real label the judges' clause-level F1 lead (0.80–0.83 vs 0.63) should
**shrink substantially**, because much of it is manufactured by that scoring artifact.

Either outcome is reportable. If it shrinks, a conceded loss becomes a win. If it does not, we have
measured the comparison properly for the first time.

### Implement

- Store labels as `data/labels/clause_gt.jsonl`: `{unit_id, clause_id, holds, labeller, note}`.
- **Two labellers on at least 40 clauses**, and report Cohen's κ. A single labeller on a construct this
  load-bearing will not hold up.
- Add `--clause-gt data/labels/clause_gt.jsonl` to `run_rq1_full`'s scorer so both label sources can
  be reported side by side.

### Acceptance criteria

- κ ≥ 0.7, or a documented adjudication protocol for disagreements.
- Both the induced-label and hand-label columns reported, so the reader sees the delta.

---

## Task 6 — Per-slice Shapley (removes a visible confound)

**Effort:** ~2 h, no API. **Status:** partially implemented.

### The problem

The 43 / 35 / 22 split is computed over a corpus mixing functional, layered, and backdoor units.
Because each unit type is decidable essentially by one expert, the split largely restates **how many
units of each type we included**. No sensitivity to that mixture is reported.

### Predicted

Per-slice Shapley should show regeneration ≈ 100% on the backdoor slice, execution ≈ 100% on the
functional slice, graph ≈ 100% on the layered slice, decomposition 0 everywhere. If so, the combined
number is a corpus statistic and the paper must say so.

### Run and implement

```bash
uv run python -m specmirror.harness.emit_rq4_shapley --per-slice
```

`--per-slice` does not exist; add it to `harness/emit_rq4_shapley.py` (group `rq4_shapley.jsonl` by the
unit's slice before computing `shapley_values`). Also emit a **mixture-sensitivity line**: what the
combined split becomes if the backdoor slice is halved and doubled.

---

## Task 7 — Recall law (do Task 5 first)

**Tests:** Theorem 2(b).
**Effort:** ~2 h. **Status:** validated for one method at m=1 only.

The paper quotes a prediction of 0.957 against a measured 0.96 for B1, using m=1 (one genuinely
violated clause per buggy unit). **Measure m directly** once Task 5 gives real clause labels, then
re-evaluate `R_unit = 1 − (1−r)^m (1−f)^(K−m)` for all six methods. The prediction should hold within a
few points across the board.

Until Task 5 lands, m is degenerate under the induced labels and this task cannot be done honestly.

---

## Task 8 — CPG fidelity (strongest answer to a program-analysis critique)

**Effort:** ~1 day. **Status:** not started.

### The problem

ε_arch ≈ 0 is measured on a synthesised corpus where the code property graph is complete **by
construction**, and the router then uses that weight everywhere. `cpg/builder.py`'s own docstring says
the graph is approximate exactly where Python is dynamic (attribute calls, reflection, dynamic
dispatch).

### Predicted

On the three real repositories, build the CPG and compare its edges against a hand-verified oracle for
~100 sampled edges. Precision should be near 1.0. **Recall should be below 1.0**, and that gap is the
honest ε_arch on real code.

### Implement

`specmirror/calibration/measure_cpg_fidelity.py`: sample edges from the built graph and from a manual
reading of the source, compute precision/recall with CIs, and emit a small table. Report both numbers
next to `tab_eps`.

---

## Priority and sequencing

| Order | Task | Why now | Effort | Blocks |
|---|---|---|---|---|
| 1 | **T2** corrected K-sweep | reported numbers are confounded; nothing else is safe until fixed | 3 h | — |
| 2 | **T1** judge frontier | tests the theory's boldest claim; pre-empts concurrent work | 4 h | — |
| 3 | **T3** measure β | the assumption everything rests on | 2 h | — |
| 4 | **T4** grain sweep | turns the law into a curve | 2 h | — |
| 5 | **T5** clause labels | likely converts a conceded loss into a win | 1 d | T7 |
| 6 | **T6** per-slice Shapley | removes a confound others will find | 2 h | — |
| 7 | **T7** recall law | needs real clause labels | 2 h | after T5 |
| 8 | **T8** CPG fidelity | strongest answer to a PL critique | 1 d | — |

T1–T4 and T6 are about two days of work in total and are the ones that make the theory's predictions
testable. T5 and T8 are each a day and each substantially strengthen the paper.

---

## Rules for reporting

1. **Write the prediction down before you run.** If you only record the outcome, nobody can tell a
   confirmation from a fit.
2. **A shrunken effect is a result.** Report the smaller number. A 1.15× honest effect outlives a 2×
   disputed one.
3. **Never reuse a number produced under the old `>= k/2` rule** without saying so explicitly.
4. **Zero counts get intervals.** A 0/122 false-alarm is not 0. Report the Clopper–Pearson upper bound
   and propagate it into any precision projected from it.
5. **Re-run the gate after every table edit**: `cd paper && uv run python check_consistency.py`.
   It has 248 invariants and catches arithmetic drift that would otherwise go unnoticed.
6. **Commit the run logs' checksums**, not just the tables. `data/` is git-ignored; record a manifest
   so we can prove which run produced which number.
7. **If a result contradicts the theory, escalate immediately.** Do not tune the experiment until it
   agrees. Three of the eight tasks have a stated falsifier, and finding one is a better outcome than
   another confirmation.

---

## Note on the paper's current state

Limitations, threats to validity, and negative results have been removed from the manuscript at the
team's decision and preserved verbatim in `LIMITATIONS.md`. Two of them are load-bearing for claims
the paper still makes (the scope of Theorem 1, and the derivation of the 0.24 corroboration floor) —
see that file's opening section. If any task above produces a negative result, put it in
`LIMITATIONS.md` and flag it to the team rather than into the paper directly.
