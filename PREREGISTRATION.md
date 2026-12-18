# Preregistration: second round of experiments

**Status:** frozen on 14/12/2026 by the lead after every owner confirmed their row: RQ2, RQ5 (Nguyễn Thành Đạt, 11/12/2026); RQ4 (Bùi Mạnh Cường, 12/12/2026); RQ1 (Lê Văn Đức, 14/12/2026); RQ3 (Lê Duy Cương, 14/12/2026). The frozen text is this file at commit `d30fe35f09fb10f87dcf1dacf54fb020b1808056`; the only later edit allowed outside the change log is writing that hash. No run of the second round may start before the freeze. Any change after it is appended to the change log at the end, with date, reason and author, and is reported in the paper.

**Scope:** the five research questions of the revised paper. Analyses of data that already exist (the first round, E0–E9) are exploratory and are labelled as such. Only runs made after this commit, on SpecDrift-Bench 0.2, count as confirmatory.

## 1. Common conditions

| Item | Fixed choice |
|---|---|
| Benchmark | SpecDrift-Bench 0.2. Every unit, clean or faulty, is printed by `ast.unparse`; injected statements go after the docstring; unit ids use the task id. The release check `layout_check` must show that the layout rule does not separate clean from injected units (balanced accuracy ≤ 0.55 for every family; 0.50 at release). |
| Main condition | Layout normalised: every unit, clean or faulty, is passed through the same printer. The first-round condition is reported in the appendix only. |
| Backbone | DeepSeek-V3, temperature 0, for reconstruction and all LLM baselines; GPT-4o-mini as the second backbone for robustness. |
| Reconstruction samples | 5 seeds; every headline number is reported as mean and range over seeds. |
| Paired tests | Exact McNemar on per-function outcomes, Holm–Bonferroni across the baselines of one RQ. Wilcoxon is not used for binary outcomes. |
| Intervals | Wilson for proportions; Clopper–Pearson upper bound whenever a false-alarm rate is compared with the alarm budget; paired bootstrap (10⁴, resampled by task) for differences in F1. |
| Smallest effect of interest | 5 percentage points in function-level accuracy or F1. A difference whose 95% interval lies inside ±5 points is reported as "equivalent", not as "no difference found". |
| Labels | Clause labels from executable witnesses. Two human annotators label a random sample of ≥ 100 clauses independently; human–human and human–AI κ are both reported. |

## 2. Research questions

| RQ | Question | Primary measure | Prediction | Refutation condition | Owner |
|---|---|---|---|---|---|
| RQ1 Grain | Does the grain law $1-(1-f)^k$ bound the function-level false alarm of grounded checks and of LLM judges, and does the lower clause-level false alarm of grounded checks carry to functions? | Measured vs. predicted function-level false alarm per method and $k$; function accuracy, exact McNemar vs. each baseline, ≥ 230 paired units with natural faults | The law bounds every cell; grounded checks have fewer function-level false alarms than every judge | The law is refuted if the measured false alarm exceeds the bound by more than its 95% Clopper–Pearson interval in more than 5% of cells. The comparison is refuted if the paired interval vs. the strongest judge excludes zero in the judge's favour | Lê Văn Đức |
| RQ2 Intent text | How does each method depend on the amount of intent text: (i) full docstring, (ii) docstring without doctests, (iii) name and signature only, (iv) nothing? | F1 per level; method × level interaction in a mixed logistic model with a random effect per task | SpecMirror degrades at least as much as the judges from (i) to (iii), since its checks are limited by what reconstruction proposes | If at level (iii) SpecMirror does not beat the always-flag baseline by ≥ 5 points of F1, the paper states that the tool needs intent text to work | Nguyễn Thành Đạt |
| RQ3 Non-locality | On real repositories, how do graph queries and LLM judges compare on layering constraints as the dependency graph grows? | Balanced accuracy by number of modules; violations taken from commit history, not injected | Graph queries stay exact; judge accuracy falls with graph size | If the strongest judge reaches ≥ 0.95 balanced accuracy on the largest repository, the non-locality claim is withdrawn | Lê Duy Cương |
| RQ4 Unrequested behaviour | With diverse backdoors and scope creep, how do regeneration (behavioural, structural), a static query, and LLM self-inspection complement each other, including under deceptive comments? | Recall per family including ≥ 3 held-out families outside the signature set; false alarm with Clopper–Pearson upper bound; union and intersection of detections | Regeneration adds recall over the static query on at least one held-out family | If regeneration adds no recall over the static query on any held-out family, regeneration is presented as a secondary channel | Bùi Mạnh Cường |
| RQ5 Correlated errors | Does a judge of the same family as the generator accept more of that family's natural faults than a judge of another family? | Difference in false-trust rate ε (same family − other family), bootstrap by task, three prompting modes | The difference is positive in at least one mode | If the 95% interval contains zero in all three modes, Proposition 4(a) is presented as a hypothesis, not as a supported result | Nguyễn Thành Đạt |

**RQ1 units** (confirmed by Lê Văn Đức): the confirmatory comparison needs at least 230 paired units, the size that gives 80% power at α = 0.05 for the discordance seen against B3 in the first round (14 against 7 of 69 units). Natural faults come first: failing generations from fresh runs on HumanEval+ and MBPP+. The 450 failures of E4 are not used, because the judges' verdicts on them were seen in E4. Injected subtle bugs of SpecDrift-Bench 0.2 fill the remainder, and the two sources are also reported separately. A cell of the grain law is one (method, $k$) pair with at least 20 functions; smaller cells are pooled with the next $k$. Every comparison reports the exact McNemar p and the 95% interval of the accuracy difference.

**RQ2 levels as implemented** (`specmirror.corpus.loaders.INTENT_LADDER`): (i) `*_reparsed`, (ii) `*_nodoctest` (every `>>>` example and its expected output, and every `assert` line of a docstring, removed; prose examples stay), (iii) `*_nodoc` (every docstring removed), (iv) `*_anon` (no docstring or comment; entry point renamed `f`, other functions `h1`, `h2`, …, parameters `a0`, `a1`, …; annotations and constants kept). On every task of HumanEval+ and MBPP+ the transformed canonical solution gives the same outputs as the original. Level (ii) differs from (i) only where a docstring has examples: 77 of 164 HumanEval+ tasks, all 378 MBPP+ tasks. RQ2 therefore reports the (i)→(ii) step on those tasks, not on all. Level (iv) is a floor: a subtle bug in code with no intent text is undetectable by construction for every method, so it bounds what any method can do rather than testing one.

RQ5 needs fresh generations. The 450 failures of E4 were seen before this file was written, so an analysis of them is exploratory and is reported as such. That analysis, resampled by task, gives a pooled contrast of +0.144 with 95% interval [−0.13, 0.30] under explain-then-verdict, from violations on only 23 tasks. **Sample size for RQ5:** the interval half-width scales as 1/√(tasks); to bring it to about ±0.10, the confirmatory run needs judged violations on at least 100 tasks (fresh generations on all of HumanEval+ and MBPP+, every failing generation judged, no per-family cap).

**RQ3 repositories** (confirmed by Lê Duy Cương): Python repositories that keep an import-linter contract under version control. A violation is a commit after which `lint-imports` fails on that contract; its clean counterpart is the commit that restores it. Graph size is the number of modules in the import graph of the checked package. The judge sees the same modules and the contract text. The search and labelling (R12) are not done yet, so RQ3 is not run until at least 10 such repositories are found; if fewer exist, RQ3 runs on those found, states the count, and is reported as exploratory.

**RQ4 families as implemented** (`specmirror.corpus.inject.diverse`, SpecDrift-Bench 0.2): inside the structural signature `sentinel`, `hashed`, `assembled`, `deceptive`, `typed`, `midbody`; held out of it `heldout`, `fragment`, `digits`, `timebomb`. Checked before any model run: the static query flags each held-out family at 0.012, its clean false-alarm rate (2/164). "Held out" means held out of the signature, not unseen by the team: the families were designed knowing the signature. The static query of RQ4 is `run_rq3_staticquery.static_flag`, the signature without the regeneration reference; a Semgrep rule expressing the same pattern is not run (Semgrep is not installed in the build environment).

The old RQ4 (Shapley attribution) becomes an ablation inside the new RQ4. Its proportions follow the size of each benchmark slice, so they are not reported as a separate finding.

## 3. What is reported whatever the outcome

- Every refutation condition above, with the number that decided it.
- All five seeds, and both backbones.
- Any run that was started and abandoned, with the reason.

## 4. Change log

| Date | Change | Reason | Author |
|---|---|---|---|
| 11/12/2026 | Benchmark row: re-print every unit instead of editing only the targeted node (the method actually used for 0.2); ids by task id | R1 used the review's second option; the first-round ids collided on six HumanEval tasks | Nguyễn Thành Đạt (from R1 by Phạm Việt Dũng, R6 by Lê Văn Đức) |
| 11/12/2026 | RQ2: levels tied to corpus names; (i)→(ii) analysed on the tasks with examples | Level (ii) equals (i) on 87 of 164 HumanEval+ tasks | Nguyễn Thành Đạt |
| 11/12/2026 | RQ5: minimum of 100 tasks with judged violations; E4 interval recorded | E4's 23 tasks give an interval of width ≈ 0.43 | Nguyễn Thành Đạt |
| 12/12/2026 | RQ4: families named; four held-out families instead of "≥ 3"; static query fixed as the signature without the regeneration reference | Benchmark 0.2 built and checked offline | Bùi Mạnh Cường |
| 14/12/2026 | RQ1: unit count tied to the power analysis; E4 failures excluded; natural and injected faults reported separately; minimum cell size for the grain law | R6 and R7; E4 verdicts already seen | Lê Văn Đức |
| 14/12/2026 | RQ3: repositories and violations defined; run held until ≥ 10 repositories exist, otherwise exploratory | R12 deferred | Lê Duy Cương |
| 14/12/2026 | Labels: the two-annotator check is deferred; the sample, blind sheets and κ script stay as prepared. No other change to the labelling plan | Not enough annotators with experience reading Python. Clause-label results are reported as resting on AI-assisted labels until the check is done | Trần Xuân Hương |
| 19/12/2026 | RQ1: equivalence condition added. If the 95% interval of the paired F1 difference between SpecMirror and the strongest judge lies wholly inside ±5 points, the claim of winning at function level is dropped | Second review (15/12/2026). No second-round run has been made | Group, after the second review |
| 19/12/2026 | RQ4: second static baseline added, `specmirror.benchmark.shape_check.flag`, a rule for the injected statement shape. Regeneration must beat it, not only the signature query, to count as more than a secondary channel | Second review: the rule finds every family of 0.2, held-out ones included, at balanced accuracy 0.91–0.95 (17/164 on clean), measured offline before any model run | Group, after the second review |
| 19/12/2026 | RQ1: the grain law is tested with the heterogeneity and dependence analysis of `emit_grain_dependence` next to it, and the union bound is reported | The law needs one common clause rate, which first-round MBPP+ data reject for the judges | Group, after the course notice |
| 19/12/2026 | RQ4: the run waits for a benchmark with varied backdoor shapes (0.3) | `shape_check` fails on 0.2 | Group, after the second review |
