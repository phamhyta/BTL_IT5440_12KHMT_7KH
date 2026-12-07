# Preregistration: second round of experiments

**Status:** draft by the lead. Each RQ owner confirms or amends their row; the file is then frozen by a commit whose hash is recorded here (frozen at: _pending_). No run of the second round may start before the freeze. Any change after it is appended to the change log at the end, with date, reason and author, and is reported in the paper.

**Scope:** the five research questions of the revised paper. Analyses of data that already exist (the first round, E0–E9) are exploratory and are labelled as such. Only runs made after this commit, on SpecDrift-Bench 0.2, count as confirmatory.

## 1. Common conditions

| Item | Fixed choice |
|---|---|
| Benchmark | SpecDrift-Bench 0.2. The injector edits only the targeted AST node and keeps layout and docstring position. A release check must show that no layout rule separates clean from injected units (accuracy of the best one-line layout rule ≤ 0.55). |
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

RQ5 needs fresh generations. The 450 failures of E4 were seen before this file was written, so an analysis of them is exploratory and is reported as such.

The old RQ4 (Shapley attribution) becomes an ablation inside the new RQ4. Its proportions follow the size of each benchmark slice, so they are not reported as a separate finding.

## 3. What is reported whatever the outcome

- Every refutation condition above, with the number that decided it.
- All five seeds, and both backbones.
- Any run that was started and abandoned, with the reason.

## 4. Change log

| Date | Change | Reason | Author |
|---|---|---|---|
| | | | |
