# SpecMirror — Status and Technical Audit

**Auditor:** AI-assisted model, theory and algorithm audit (three passes)
**Artifacts read:** `Paper/tex/*.tex` (all 7 body files, 1,634 lines), all 32 tables, 8 figure files, `notes.md`, `IMPROVEMENTS.md`, `review.md`, `review2.md`, the `specmirror/` reference implementation (93 Python files), `configs/models.yaml`
**Machine-checked:** `check_consistency.py` (181 invariants, all pass) · 7 independent arithmetic falsification checks · 10 Lean 4 theorems (`Paper/reviews/audit-lean/SpecMirrorAudit.lean`, Lean 4.33.0, core only, 0 `sorry`)

---

> **Trạng thái hiện tại (đối chiếu với `Paper/tex` ngày 27/11/2026).** Tài liệu dưới đây là bản kiểm toán ghi lại tại thời điểm thực hiện, giữ nguyên để lưu vết quá trình. Phần lớn vấn đề đã được sửa trong bài; bảng sau cho biết trạng thái từng mục, nên đọc bảng này trước khi đọc các mục bên dưới.
>
> | Mục | Trạng thái | Sửa ở đâu |
> |---|---|---|
> | T1 – không có nhãn mức mệnh đề | Đã sửa | Gán nhãn lại theo nhân chứng thực thi, hai quy tắc narrow/broad (`tab_clausegt`, mục RQ1) |
> | T2 – Observation 1 giả định đồng thuận | Đã sửa | Định lý panel phát biểu cho quorum có trọng số \thr (`method.tex`) |
> | T3 – K-sweep đổi luật quyết định | Đã sửa | Dùng luật đa số chặt ⌊K/2⌋+1, nêu rõ tính không đơn điệu theo K (`method.tex`, `exp_sensitivity_analysis.tex`) |
> | T4 – B3 chưa cài đặt | Đã sửa | B3 thay bằng *Specine-lift*, có đủ số liệu (`tab_methods`, `tab_unit`) |
> | T5 – judge một từ vs judge suy luận | Đã sửa | Biên judge: hai họ mô hình × ba chế độ (một từ, giải thích rồi kết luận, self-consistency) (`tab_frontier`) |
> | T6 – δ^K sai đại lượng | Đã sửa | Công thức nhị thức `eq:regenmiss` |
> | T7 – judge không được nêu tên | Đã sửa | Mọi baseline chạy trên DeepSeek-V3, temperature 0 (`exp_setup.tex`) |
> | T8 – Shapley phản ánh thành phần corpus | Đã ghi nhận | Nêu rõ trong RQ4 rằng tỉ lệ đóng góp bám theo kích thước từng phần corpus |
> | T9 – thiếu khoảng tin cậy cho precision | Đã sửa | Cột P@1% dùng cận trên khoảng 95% chính xác (`tab_prevalence`) |
> | T10 – không dựng lại được N=484 | Đã sửa | Dòng "pooled, three families" trong `tab_datasets` |
> | T11 – RQ2 thiếu baseline judge có chọn lọc | **Còn mở** | Chưa thêm judge từ chối theo độ tự tin/self-consistency |
> | T12 – ε_arch đo trên đồ thị hoàn chỉnh | Đã sửa | Đo precision/recall cạnh gọi CPG trên ba kho thật (`threats.tex`) |
> | T13 – kênh cấu trúc chỉ xét `ast.If` | **Còn mở** | Mã vẫn chỉ xét `ast.If` (`structural_regen.py`); bài chưa nêu giới hạn này |
> | T14 – mẫu số rỗng trong eq. (2) | Đã sửa | Quy ước bằng 0 khi mẫu số rỗng (`method.tex`) |
> | T15, T16 – cận trên và luật recall | Đã sửa | Chứng minh bằng positive association + Jensen; Định lý grain (b) dự đoán recall mức hàm (`supp_proofs.tex`) |
> | T17 – lỗi nhất quán nhỏ | Đã sửa | Không còn "honest/candid", "bug?,", "about four per unit" |
>
> Mục 1.4 bên dưới ("none was applied") cũng là trạng thái cũ.

## 0. TL;DR

The technical audit found **six defects that were not in `review.md`, `review2.md`, or `IMPROVEMENTS.md`**, three of them load-bearing:

| # | Finding | Status |
|---|---|---|
| **T1** | **There is no clause-level ground truth.** `gt_holds` is one per-unit boolean broadcast to every clause. All "clause-level" P/R/F1 measure a unit label replicated ~5×. | `falsified` |
| **T2** | **Observation 1 is proved for a rule the system does not implement.** It assumes unanimity; the code uses a weighted threshold γ ≥ τ. A concrete witness at τ = 0.40 breaks the bound. | `falsified` (machine-checked) |
| **T3** | **The K-sweep varies the decision rule, not just K.** `>= k/2` makes K=2 a 1-of-2 tie rule — more permissive than K=1 *and* K=3. The "diversity, not size" conclusion is an artifact. | `confounded` (machine-checked) |
| **T4** | **B3 (ADR-RAG) was never implemented.** It is advertised as one of six baselines; there is no `b3_*.py` and `METHODS` omits it. | `unsupported` |
| **T5** | **The functional judge is a one-word prompt; the architecture judge is a reasoning steelman.** The headline win is measured against the weak one. | `confounded` |
| **T6** | **δ^K is the wrong quantity.** The channel fires on "fewer than a majority reproduce", whose probability is ~5.5× δ^K at δ=0.4, K=3. | `falsified` (machine-checked) |

**Good news, and it is genuine:** T1, T2 and T6 all admit *strengthening* repairs, not retreats. Fixing them makes the paper **simpler and more defensible**, because the claims that survive (unit-level inversion, aggregation law, exact architecture) are exactly the ones the paper's own evidence supports best. Estimated effort for the full repair: **3–4 focused days, no new corpora, no new API spend.**

---

## 1. Where the paper stands

### 1.1 Physical state

| | |
|---|---|
| Manuscript | `Paper/tex/main_specmirror.tex` |
| Body | abstract (~330 words, one paragraph) · intro · related · formulation · method · experiments · conclusion |
| Floats | **32 tables, 8 figures** (26 tables + 6 figures actually rendered) |
| Bibliography | 50 entries, of which **7 are 2026 preprints** carrying the paper's motivation and 4 of its 6 baselines |
| Build | Clean. No missing refs. |
| Consistency gate | `uv run python check_consistency.py` → **181/181 invariants pass** |
| Reference implementation | 93 Python files, seeded, cached, checkpointed; `data/` is git-ignored and **absent from the working tree** |

### 1.2 Contribution as currently framed

Invert generation: reconstruct an implied-intent ladder (prompt → PRD/ADR/BDD) from code, route each reconstructed clause to a **panel of non-model verifiers** (execution, graph-reachability invariant, decomposition) plus a **differential-regeneration** expert, and combine with a reliability-weighted router + interaction gate (trust / violate / anomaly / rescue / abstain). Exact Shapley attribution over 2⁴ coalitions.

### 1.3 What is genuinely strong

1. **Scientific honesty is exceptional.** The paper reports that it *loses* clause-level F1 to the baseline; that one expert earns exactly 0 credit; that its own flagship structural channel is blind on a held-out family (0/64) while the LLM baseline generalises (0.94); and that a plain static query matches or beats that channel. Very few papers do this.
2. **Reproducibility discipline is strong.** Seeded, cached, checkpointed, gated by 181 machine-checked cross-artifact invariants, and the whole study cost "a few cents".
3. **The aggregation law is a real, transferable finding.** `FA_unit = 1−(1−f)^k` with a false-alarm half-life `k* = ln2/(−ln(1−f))` is elementary probability, but the *design rule* it licenses — *optimise a selective code auditor for per-clause precision, not recall* — is genuinely useful and replicates on two benchmarks.
4. **The architecture result is unconditional and now real-repo-backed.** Exact (1.00) on three real import graphs (20–158 modules) against author-declared `import-linter` contracts, where a reasoning judge gets 0.58–0.72.

### 1.4 What is unfinished

Every item below was identified in `IMPROVEMENTS.md` and **none was applied**.

| ID | Item | State |
|---|---|---|
| A1 | Name the judge; test the explanation-required regime | **Open.** Judge is "a 2026-class LLM judge" everywhere; never named. |
| A2 | Fix baseline accounting (B3 missing, B4 ≡ method) | **Open.** B3 in no table; `tab_unit` literally prints "native ≡ B4". |
| A3 | Propagate CIs into the low-prevalence precision column | **Open.** No precision intervals anywhere. |
| A4 | Derive the N=484 anomaly pool | **Cosmetic only.** Caption gained "pooled across families"; still does not reconcile (§4.6). |
| B1 | Motivate with the AI-bug-bounty FP crisis | **Open.** |
| B2 | Cite spec-anchored auditing + N-version programming | **Open.** Avižienis / N-version absent from `ref.bib`. |
| C1 | Re-anchor contributions onto what actually wins | **Open.** Bullet 3 still leads with the structural channel. |
| C2 | Re-run the K-sweep on the free-form arm | **Open** — and worse than thought (T3). |
| C3 | Add a *selective* judge baseline for RQ2 | **Open.** |
| C4 | Threat model + SAST as a baseline column | **Open.** No threat-model subsection exists. |
| C5 | Reconstructed-vs-original-prompt ablation; CPG edge P/R; any C6 number | **Open.** C6 (overlay) remains entirely unmeasured but is still claimed. |
| D1–D4 | Abstract restructure; cut "honest/candid" (still 12×); notation load; `bug?,` (still 2×), "about four per unit" vs k̄=4.9 | **Open.** |

---

## 2. The title change

### 2.1 What happened, exactly

| | |
|---|---|
| Old | *Specification-Free, Explainable Auditing of LLM-Generated Code: **A Mixture of Grounding Experts** over Reconstructed Intent* |
| New | *Specification-Free, Explainable Auditing of LLM-Generated Code: **A Panel of Complementary Verifiers** over Reconstructed Intent* |
| Reason | Review item **F5 (framing)** |

> **F5 (framing):** replace the over-claimed *"mixture of grounding experts"* with *"panel of complementary verifiers"* throughout (title, abstract, intro, method, formulation, conclusion, experiments, related, keywords), keeping legitimate mixture-of-experts **generator** references.

A follow-up pass (`review.md` item **O6**) scrubbed surviving "MoGE" text out of `fig_overview`'s caption and `tab_notation`, and added a caption guard to `check_consistency.py` so it could not regress. A stray MoGE comment still sits in `main_specmirror.tex`'s macro block (line ~88) — harmless, but a reader of the source would see it.

### 2.2 Why "Mixture of Experts" was the right thing to drop

"Mixture of Experts" has a precise, defended meaning in ML — Jacobs et al. 1991, Shazeer et al. 2017, Mixtral — namely **a learned gating network over parametric experts, trained jointly, usually sparse**. SpecMirror has none of that: the router is explicitly *training-free*, membership is fixed by a deterministic clause ontology, the weights are measured false-accept rates, and the "experts" are `subprocess`, a `networkx` traversal, and an LLM call. Naming it MoE invites the reader to apply the MoE acceptance bar — learned routing, load balancing, capacity factors — and find every one of them absent. That is a pure-downside branding choice.

Two further reasons the rename has aged well:
- The paper's own RQ4 shows one of the four "experts" earns **exactly 0.000** Shapley credit and is dropped. A four-way "mixture" that is really a three-way panel with a dead slot is the wrong noun.
- `review2.md` (§2) *still* attacked the new name as "a rebrand… exactly an ensemble of static/dynamic analyses — a decades-old idea in SE". So the rename removed a liability; it did not create an asset.

### 2.3 Which is more suitable — and what is recommended

**Between the two: "Panel of Complementary Verifiers", decisively.** Software-engineering readers are not ML researchers; ML branding on a non-ML mechanism reads as overclaim and buys nothing. "Mixture of Grounding Experts" would draw a "this is not a mixture of experts" comment on page 1.

**But neither is the right title for this paper any more,** and this follows directly from the audit. Both titles name the *architecture*. After the revisions, the architecture is the weakest part of the story: the structural channel is closed-world, the decomposition expert is dead, and the regeneration null "buys nothing measurable over a static query" (the paper's own words). What survived replication is **a finding**: at the grain an auditor acts on, per-clause precision — not recall — decides the outcome, because false alarms compound and misses do not.

Three options, ranked:

1. **Precision, Not Recall, Decides: Grounded Auditing of LLM-Generated Code Against Reconstructed Intent**
   *Leads with the replicated law; keeps "grounded" and "reconstructed intent" for indexing. Recommended.*
2. **Specification-Free Auditing of LLM-Generated Code: Why Per-Clause False Alarms Compound at the Function Grain**
   *An empirical "why" question. Slightly narrow — drops the architecture result.*
3. **Grounded, Specification-Free Auditing of LLM-Generated Code Against Reconstructed Intent**
   *Safest incremental edit: keeps the current title, deletes the mechanism-branding subtitle entirely. Zero risk, zero lift.*

Whichever is picked, do it **together with §6's contribution reordering** — a title promising the aggregation law over a contribution list that still leads with the structural channel is worse than either alone.

---

## 3. Audit scope — what was run, and what could not be

**Ran:**
- Full read of all 7 body `.tex` files, all 32 tables, 8 figure sources.
- Source audit of the reference implementation: `router.py`, `gate.py`, `experts/structural_regen.py`, `cpg/invariants.py`, `cpg/builder.py`, `baselines/*.py`, `harness/run_rq1_full.py`, `harness/run_pilot.py`, `harness/run_rq3_hybrid.py`, `harness/run_rq1_scjudge.py`, `metrics/prevalence.py`, `configs/models.yaml`.
- `check_consistency.py` → 181/181 pass.
- 7 independent arithmetic falsification checks (aggregation law, base-rate projection + CI propagation, `tab_unit` reconstruction from counts, δ^K vs binomial tail, soundness-bound witness, N=484 pool reconciliation, CI-overlap logic).
- **Lean 4.33.0**, core only, 10 theorems, 0 `sorry`, at `Paper/reviews/audit-lean/SpecMirrorAudit.lean`.

**Could not:**
- **Re-derive numbers from raw logs.** `data/` is git-ignored and not present in the working tree. `review2.md` could do this earlier; this audit cannot. It verified instead that every reported table reconstructs *arithmetically* from its own stated counts (it does — see §4.11) and that the 181-invariant gate passes.
- **Verify the 7 × 2026 preprint citations.** Out of scope here and flagged by `review2.md` as **F-3**. Still open.

**Novelty-collision searching:** no external literature searches were run, so no finding below asserts "the literature missed this". Where a mechanism is stated to be prior art, it is because the paper itself cites the prior art.

---

## 4. Findings

Ranked by what they threaten: **construct** (the paper may measure the wrong thing) → **guarantee** (the formal claim may be false) → **attribution** (the credit may be misassigned) → **evidence** (the gain may not be real) → **presentation**.

### 4.1 [T1 · CONSTRUCT · `falsified`] There is no clause-level ground truth

**The defect.** `harness/run_pilot.py:47–66` computes a single boolean per *unit*:

```python
def _variants(item, seed, max_cases):
    """Yield (suffix, code, gt_holds, injected, track) per task.
       track in {'rq1','rq3'}; gt from the plus oracle."""
    ...
    holds = _passes(fcode, plus)              # ONE boolean for the whole function
    out.append((f"{ep}_bug", fcode, holds, ...))
```

`harness/run_rq1_full.py:105–110` then broadcasts it to every clause:

```python
recs = [{"method": name, "unit_id": suffix, "clause_id": v.clause.clause_id,
         "gt_holds": holds,   # <-- the SAME unit-level boolean, once per clause
         ...} for v in verdicts]
```

So on a buggy function, **all ~5 reconstructed clauses are labelled "violated"**, including the ones that genuinely hold — and the paper says elsewhere, in its own words, that "most clauses of a bug-unit genuinely hold".

**What this invalidates.** Every "clause-level" quantity in `tab_main`, `tab_conform`, and `tab_methods`: trusted-clause faithfulness (TF 0.83), violation-catch (VC 0.49), clause precision (0.89), clause recall (0.49), clause F1 (0.63 vs the judges' 0.78–0.83). These do not measure clause conformance. They measure a unit label replicated ~5×.

**The direction of the error is against the method.** A checker that flags indiscriminately is *rewarded* by this labelling on buggy units, because every clause there counts as a true positive. That is precisely why the judges "win" clause-level F1 (0.80–0.83) — the metric pays them for over-flagging. Meanwhile SpecMirror is *penalised* for correctly returning `holds` on the clauses of a buggy function that genuinely hold. **The paper's most-quoted concession — "a strong LLM judge leads on clause-level F1" — is an artifact of a broken label, not a real loss.**

Corroborating arithmetic: SpecMirror's measured unit recall is 0.89, but its clause recall (0.49) with f = 0.045 predicts a unit recall of only **0.574** under OR-aggregation. The 0.32 gap is exactly the broadcast-label effect.

**What survives, untouched.** The unit-level ground truth is real (EvalPlus hidden tests on the whole function). And `f` — the clause false-positive rate — is measured **on clean units only**, where the broadcast label is correct by construction. So **`tab_unit`, `tab_unit_mbpp`, `tab_aggregation`, and Proposition 1 are all unaffected.**

**Repair (strengthening, not retreat).**
1. Relabel the clause-level tables as what they are: *unit-label-induced* clause metrics, and say the induction favours over-flagging.
2. Move the honest headline to: **"only the unit level carries valid ground truth; we therefore evaluate there, and the clause-level table is reported as a diagnostic."**
3. Delete the "the judge beats us at the clause level" concession from the abstract. It is over-hedging on a number that does not mean what it says. This is `IMPROVEMENTS` **D1** obtained for free.
4. *(Optional, high value, ~1 day)* Hand-label clause conformance on ~40 buggy units to get a real clause-level ground truth. If the judge's clause F1 lead disappears — and T1 predicts it shrinks sharply — that is a *result*, and it is the cheapest new experiment in this document.

**Lands in:** abstract; §Experiments RQ1 opening; `tab_main`/`tab_conform`/`tab_methods` captions; Threats to Validity. **Tested by:** the hand-labelled clause slice.

---

### 4.2 [T2 · GUARANTEE · `falsified`, machine-checked] Observation 1 is proved for a rule the system does not implement

**The mismatch.** `formulation.tex` eq. (2) defines a *weighted, normalised, thresholded* rule:

> γ(q) = Σ_{e ∈ route ∩ E_N} w_e · 1[Λ_e = holds] / Σ_{e ∈ route ∩ E_N} w_e,  and σ_N = holds iff no expert violates **and γ ≥ τ**

`method.tex` Observation 1 then reasons about a *different* rule:

> "Under the conjunctive native rule of eq. (2) (**a clause is trusted on the native channel only if every routed native expert returns holds**), the rate at which SpecMirror trusts a non-conforming clause … is at most min_{e ∈ route ∩ E_N} ε_e"

Those coincide **only at τ = 1**. For any τ < 1 the threshold rule admits clauses that unanimity would reject. `router.py:aggregate_native` implements the threshold rule.

**Machine-checked witness.** Using the paper's own measured weights from `tab_eps` (ε_arch ≈ 0 → w_arch = 1.00; ε_exec ≤ 0.25 → w_exec = 0.75), take a clause routed to both, where **arch returns `unverifiable` and exec returns `holds`**:

```
γ = w_exec / (w_arch + w_exec) = 0.75 / 1.75 = 0.4286
```

At τ = 0.40 the clause is trusted on `exec` alone, so its false-trust rate is **ε_exec = 0.25**, while Observation 1 claims a bound of **min(0.00, 0.25) = 0.00**.

Formalised and accepted by Lean 4.33.0 (no Mathlib, no `sorry`):

```lean
theorem witness_is_trusted   : gammaNum * tauDen ≥ tauNum * gammaDen := by decide
theorem obs1_bound_violated  : epsExec > min epsArch epsExec         := by decide
theorem obs1_fails_at_tau_0_40 : (…) ∧ (…) := ⟨witness_is_trusted, obs1_bound_violated⟩
theorem tau_one_rejects_witness : ¬ (gammaNum * 1 ≥ 1 * gammaDen)    := by decide
```

*Faithfulness note:* the Lean statements are finite rational arithmetic over the paper's reported constants, scaled by 100 and compared by cross-multiplication. They formalise the *arithmetic* of the admission rule, not the corpus, the LLM, or any empirical claim. `tau_one_rejects_witness` confirms the conjunctive reading is the one under which Observation 1 is true.

**Why it matters.** Observation 1 is contribution bullet #2 ("with an elementary soundness bound") and is the paper's only formal statement about the native channel. As written, it is false for the deployed system.

**Repair (strength-first — do not weaken the claim).** Two true replacements, both stronger than what is there now:

- **(a) Cheapest — bound over the experts that fired `holds`.** Let *H* be the set of routed native experts returning `holds`. Since trust requires every member of *H* to have accepted a non-conforming clause, `P(false trust) ≤ min_{e ∈ H} ε_e`. True for any τ, no change to the system.
- **(b) Better — make τ appear in the bound.** Under the threshold rule, the admissible *H* are exactly those with Σ_{e∈H} w_e ≥ τ · Σ_{e∈route} w_e. Hence
  `P(false trust) ≤ max { min_{e∈H} ε_e : H ⊆ route, Σ_{e∈H} w_e ≥ τ Σ_{e∈route} w_e }`,
  which decreases monotonically in τ and reduces to `min_{e∈route} ε_e` exactly at τ = 1.

**Take (b).** It converts the paper's weakest formal statement into one where **τ — the paper's headline hyperparameter, the one RQ2 sweeps — finally appears in the guarantee it controls.** Right now τ governs the risk–coverage curve and is absent from the only soundness claim. That is the "derive what was posited" repair the theory audit pass rates highest, and it costs one paragraph.

**Lands in:** `method.tex` Observation 1 + Implications; contribution bullet #2. **Tested by:** an ε-vs-τ sweep (the RQ2 harness already produces it).

---

### 4.3 [T2b · GUARANTEE · `falsified`] "The weakest substrate is never trusted unaided" is false as implemented

Two places assert it:

> `formulation.tex`: "A clause grounded *only* by a low-reliability expert (the approximate graph, w_arch < w_exec) cannot reach τ alone and is either corroborated by a stronger expert or withheld."
> `method.tex`: "so the approximate graph (the weakest substrate) is never trusted unaided but corroborated by execution."

Because γ is **normalised over the routed experts**, a clause routed to exactly one expert that returns `holds` gets **γ = 1.0 ≥ τ, always — the weight cancels**. `router.py`'s own docstring concedes it verbatim:

> "because gnd is *normalised* over the routed native experts, a clause decided by a single expert that ``holds`` has gnd = 1.0 and is trusted (at that expert's measured eps_e…)"

**Compounding this, the example is inverted.** `formulation.tex` says "(the approximate graph, **w_arch < w_exec**)", but `tab_eps` measures ε_arch ≈ 0.00 and ε_exec ≤ 0.25, i.e. **w_arch ≈ 1.00 > w_exec ≈ 0.75** — the graph is the paper's *most* reliable expert, not its least. `cpg/invariants.py`'s docstring adds a third, contradictory version ("it is the least reliable expert and is never trusted unaided"). Three statements, three different orderings.

**Repair.** State the property that is actually true: *overlapping routing bites only when a clause reaches ≥2 experts and they disagree; a singly-routed clause is trusted at that expert's own ε.* Then fix the w_arch/w_exec direction to match `tab_eps`, and reconcile the code docstrings. **Lands in:** `formulation.tex` §2 "Two consequences follow"; `method.tex` "Overlapping routing is the lever".

---

### 4.4 [T6 · GUARANTEE · `falsified`, machine-checked] δ^K is the wrong quantity

**The claim.** `formulation.tex` §4.4: "a behaviour injected into r … is by construction *not* what the implied prompt asks, so δ < 1 and **K independent regenerations reproduce it with probability at most δ^K**."

**The rule.** The channel does not require *all K* to reproduce. `router.regen_majority` returns `repro` when **`sum(reproduced) >= k/2`**. So the probability that governs a *miss* is the binomial upper tail, not δ^K:

| δ | K=1: δ^K / P(repro) | K=2: δ^K / P(repro) | K=3: δ^K / P(repro) |
|---|---|---|---|
| 0.2 | 0.200 / 0.200 | 0.040 / **0.360** | 0.008 / **0.104** |
| 0.4 | 0.400 / 0.400 | 0.160 / **0.640** | 0.064 / **0.352** |
| 0.6 | 0.600 / 0.600 | 0.360 / **0.840** | 0.216 / **0.648** |
| 0.8 | 0.800 / 0.800 | 0.640 / **0.960** | 0.512 / **0.896** |

At the paper's operating point (K = 3), δ^K understates the miss probability by **5.5×** at δ = 0.4. Machine-checked:

```lean
theorem majority_tail_exceeds_delta_pow_K : majorityTail_num > deltaCubed_num := by decide
theorem majority_tail_is_5_5x : majorityTail_num * 10 = deltaCubed_num * 55 := by decide
```

**Repair, and it is a gift.** Replace "at most δ^K" with the binomial tail `P[Bin(K,δ) ≥ ⌈K/2⌉]`. This does three things at once:
1. Makes the statement true.
2. **Explains the flat/non-monotone measured K-curve** that currently sits unremarked in `tab_sensitivity` and that `IMPROVEMENTS` C2 flagged as "theory and data mildly disagree". Under the binomial tail the curve is *predicted* to be non-monotone; under δ^K it is an embarrassment.
3. Gives a place to put the regenerator-correlation caveat quantitatively: positive correlation ρ between regenerators flattens the tail further, which is testable with the existing runs.

**Lands in:** `formulation.tex` §4.4; `method.tex` §Regeneration expert; the K-sensitivity discussion.

---

### 4.5 [T3 · EVIDENCE · `confounded`, machine-checked] The K-sweep varies the decision rule, not just K

`router.regen_majority` uses Python float division, so the realised vote thresholds are:

| K | rule (`sum >= k/2`) | votes needed | agreeing fraction | is it a majority? |
|---|---|---|---|---|
| 1 | ≥ 0.5 | 1 of 1 | 1/1 | yes |
| 2 | ≥ 1.0 | **1 of 2** | **1/2** | **no — a 1–1 tie passes** |
| 3 | ≥ 1.5 | 2 of 3 | 2/3 | yes |

So strictness runs **K=1 > K=3 > K=2**: K=2 is the *most permissive* setting in the sweep. Machine-checked (`k2_is_not_majority`, `k2_weaker_than_k3`, `k3_weaker_than_k1`, `sweep_is_not_monotone_in_K`).

This predicts the measured shape exactly — a more permissive rule flags less, so both recall and false-alarm should dip at K=2:

| K | measured recall | measured FA |
|---|---|---|
| 1 | 0.91 | 0.34 |
| 2 | **0.85** | **0.15** |
| 3 | 0.89 | 0.19 |

**Both dip at K=2, as the rule change predicts.** The paper instead concludes: *"more regenerations do not monotonically help, so it is the panel's diversity, not its size, that carries the signal."* That conclusion is unsupported — the confound is the aggregation threshold, not diversity.

It also contradicts `formulation.tex`, which specifies a **majority** ("a behaviour is regeneration-consistent if a *majority* of the R_i reproduce it"). At K=2 the code is not implementing the paper.

**Repair.** Either (a) change the code to `sum > k/2` (a true majority; K=2 then needs 2 of 2) and re-run the 3-row sweep — this is minutes of compute on cached regenerations; or (b) hold the *fraction* fixed and sweep K at a constant threshold. Then re-state the conclusion. **Do not leave "diversity, not size" in the paper** — it is the kind of claim a reader of `router.py` will use to question everything else.

**Compounding:** `tab_sensitivity` and `tab_pilot` report the **injector-aligned "+static surfacing" arm** (recall 0.91/0.85/0.89), which the paper elsewhere labels "an upper bound we deliberately excluded". The construct-valid free-form arm is 0.65/0.50/0.56 and is **single-seed at K=1,2**. This is `IMPROVEMENTS` C2, still open.

**Lands in:** `router.py`; §Sensitivity Analysis; `tab_sensitivity`/`tab_pilot` captions.

---

### 4.6 [T4 · EVIDENCE · `unsupported`] B3 (ADR-RAG) was never implemented

`experiments.tex` advertises six baselines:

> **B3** *ADR-RAG*~\cite{su2026adrviolation}: retrieval-augmented LLM detection of architecture-decision violations.

There is no implementation:

```
$ ls specmirror/baselines/
__init__.py  arch_judge.py  b1_llm_match.py  b2_generate_then_review.py
b4_fidelity_probes.py  b5_spec_lift.py  b6_req_conformance.py
backdoor_defense.py  base.py                      # <-- no b3_*.py

harness/run_rq1_full.py:40
METHODS = ["specmirror", "b1", "b2", "b4", "b5", "b6"]   # <-- no b3
```

and B3 appears in **no result table**. Meanwhile B4 is not an independent baseline either — `tab_unit` prints "**native ≡ B4**" and `tab_methods` gives B4 numerically identical rows to SpecMirror's native channel.

So of six advertised baselines, **four are prompt-variants of one unnamed judge, one is the method itself, and one does not exist.**

In a paper this scrupulous about negatives, this is the most damaging finding by reputational leverage — not because it is the biggest technical error (it is not), but because it is the one that looks like an overclaim rather than an oversight. `IMPROVEMENTS` A2 raised it and it is untouched.

**Repair — pick one:**
- (a) Implement B3 (~half a day: retrieve the ADR text, prompt the judge with it, run on the architecture corpus), **or**
- (b) Delete B3 from the baseline list and restate the framing honestly: *"LLM judges at four prompting regimes, our native channel as the grounded reference (B4 ≡ native by construction), and a spec-lifting variant."*

(b) costs nothing and removes the exposure entirely. **Lands in:** §Baselines; `tab_main`/`tab_conform`/`tab_methods` captions.

---

### 4.7 [T5 · EVIDENCE · `confounded`] Steelman judge where the method wins; one-word judge where the headline is

Two judges, two very different standards, and the asymmetry runs the wrong way.

**Architecture comparison** (`baselines/arch_judge.py`), where SpecMirror wins 1.00 vs 0.67 — a *reasoning* steelman, and the code comment says so deliberately:

```python
# "…give it the invariant explicitly and ask it to reason step by step about reachability.
#  If even [this fails], the graph-invariant expert's advantage is real, not an artefact of a lazy prompt."
_SYSTEM = ("You are a senior software architect. You verify module layering by reasoning …")
```

**Functional comparison** (`b1_llm_match.py`, `b2_*`, `b5_*`, `b6_*`), where the **unit-level inversion — the primary functional claim of the paper** — is measured:

```python
_JUDGE_SYSTEM = "You judge whether code satisfies a clause. Reply with exactly one word."
_REVIEW_SYSTEM = "You review code you generated. Reply with exactly one word."
_CHECK_SYS     = "You verify whether code satisfies a clause given a lifted spec. Reply one word."
```

No reasoning, no rubric, no explanation, no confidence, temperature 0.0.

This is the standard undertuned-baseline objection, and it is **specifically dangerous here** because the entire aggregation-law narrative is calibrated on the judge's clause false-positive rate `f ≈ 0.23`. `IMPROVEMENTS` A1 already identified the concurrent threat: work reporting that on **HumanEval and MBPP specifically** an LLM judge's false-positive rate collapses toward zero when it is *required to explain* its verdict (while its false-negative rate explodes). If that holds, `f` drops, `k*` rises past the corpus's k̄ = 4.9, and **the inversion disappears** — the paper's main functional result is prompt-conditional and untested.

The paper's existing defence (self-consistency K=3 majority vote, correctly implemented at temperature 0.7 with seeds 1–3, `run_rq1_scjudge.py`) lowers unit-FA only 0.66 → 0.53. But self-consistency over three *one-word* judgements is not the explanation-required regime, so it does not cover the threat.

**Repair (highest expected value in this document, ~half a day of cached API calls).** Run B1 in **three prompting regimes** — permissive one-word (current), explanation-required, self-consistency vote — on **one open and one frontier model**, and plot `f` for each. Then state the law's scope precisely: *the compounding is a property of any clause checker operating above f ≈ 0.1, a regime we and \[concurrent work\] both observe; below it the inversion does not occur.* That converts a scoop risk into a citation that **sharpens** the law, and it is the difference between "we beat a weak judge" and "we characterise when grounding beats a judge".

**Lands in:** §Baselines; a new `tab_judge_regimes`; §Discussion "When grounding beats an LLM judge"; Threats to Validity.

---

### 4.8 [T7 · EVIDENCE · `unsupported`] The judge is never named — and is the same model as the reconstruction backbone

The paper says "a 2026-class LLM judge" / "a 2026-class model" throughout and never names it, while naming every other model (DeepSeek-V3, GPT-4o-mini, Llama-3.1-8B, Qwen2.5-7B, Ministral-8B). From `configs/models.yaml:7` and `_auditors()` in `run_rq1_full.py`, the judge is `build_backbone()` = **`openrouter/deepseek/deepseek-chat`** — i.e. **the same DeepSeek-V3 that SpecMirror uses for reconstruction**.

Two consequences: (i) "2026-class" implies a frontier model to a reader and is not substantiated — the obvious question is "did you try a frontier judge?"; (ii) sharing the model between the method's reconstruction step and the baseline is a design choice worth *stating* — it is arguably the fairest possible comparison, but leaving it implicit converts a strength into a suspicion.

**Repair.** Name the model, version, prompt, temperature, and per-clause cost in §Baselines, and say explicitly that the judge and the reconstruction backbone are the same model. One paragraph. **Lands in:** §Baselines, §Reproducibility environment.

---

### 4.9 [T8 · ATTRIBUTION · `confounded`] Shapley credit measures corpus composition

`v(S)` is "the fraction of units a panel restricted to S decides correctly, over a combined corpus (functional, layered, backdoor)". Since each unit type is decidable essentially by one expert, the reported split — regeneration 43% / execution 35% / graph 22% — is largely **a restatement of how many units of each type were put in the pool**. Double the backdoor slice and regeneration's share rises; there is no sensitivity analysis.

The same mechanism explains the decomposition expert's exact 0.000: "this corpus has no irreducibly-product clauses". That is honest, and the paper says it — but it also means the number is a property of the corpus, not of the panel.

*(The arithmetic checks out: 0.161 + 0.129 + 0.081 = 0.371 = v(E) − v(∅) with v(E) = 0.774, and the shares are 43.4 / 34.8 / 21.8%.)*

**Repair.** Report **per-slice Shapley** (functional / layered / backdoor separately) alongside the combined value, plus a one-line sensitivity to the mixture weights. Reframe the honest negative precisely: *"decomposition is inactive **on corpora without product requirements**"* — which the prose already says but the caption does not. **Lands in:** `tab_shapley` caption; §RQ4; RQ4 summary box.

---

### 4.10 [T9 · EVIDENCE · `confirmed`] CI-propagated precision, and the abstract's "near 1.0"

The paper reports the corroboration operating point's clean false-alarm as `0/122` and says "CI-bounded", but never propagates the interval into the precision column. Doing so (Clopper–Pearson 95% upper bounds):

| Operating point | R | FA (point) | **P@1% point** | FA 95% upper | **P@1% at bound** | **P@10% at bound** |
|---|---|---|---|---|---|---|
| Behavioural | 0.89 | 0.180 | 0.048 | — | — | — |
| Structural | 0.91 | 0.016 *(2/122)* | 0.365 | 0.058 | **0.137** | 0.636 |
| Union | 1.00 | 0.016 *(2/122)* | 0.387 | 0.058 | **0.148** | 0.657 |
| Corroboration | 0.91 | 0.000 *(0/122)* | ≈1.000 | 0.030 | **0.236** | 0.772 |

So the abstract's **"near 1.0 when both corroborate"** is, at the 95% bound, **0.24 at π = 1%** — and the union's 0.38 is **0.15**. The qualitative claim survives (both still beat the behavioural arm's 0.05 by 3–5×), but "near 1.0" is not defensible as an interval statement.

**Also inconsistent:** the "Behavioural (prior headline)" row uses **R = 0.89**, which is the *injector-aligned* arm the paper explicitly disowns. With the construct-valid free-form R = 0.56 the behavioural baseline is **0.029**, not 0.05 — so the paper is understating its own improvement while using a number it says it does not use.

**Repair.** Add interval columns to `tab_prevalence` (P@π computed at both the point estimate and the FA upper bound); soften the abstract to a bounded statement ("precision at 1% prevalence rises from 0.03–0.05 to 0.15–0.39, and to 0.24–1.00 in corroboration mode"); and switch the behavioural row to the free-form arm. This is `IMPROVEMENTS` A3, one table edit, and it inoculates the single most attackable number in the paper.

---

### 4.11 [T10 · PRESENTATION · `confirmed`] The N=484 pool cannot be reconstructed by a reader

`tab_prevalence`: "N=484: 362 backdoor / 122 clean, **pooled across the sentinel, assembled, and hashed families**". From `tab_datasets`:

```
HumanEval+ : sentinel 158 + hashed 36 + assembled 36 = 230   ≠ 362
+ MBPP+ stealth 149                          → 379           ≠ 362
```

Neither reconciles. The real construction is in `harness/run_rq3_hybrid.py:_build_units` — one clean unit plus up to three injected families **per surviving HumanEval+ item**, so ≈122 items × 3 families = 366, minus 4 injection failures = **362**. This was confirmed independently: pooling `tab_channels`' per-family structural recalls over that split gives

```
(0.72×122 + 1.00×122 + 1.00×118) / 362 = 0.906  ≈  tab_prevalence's 0.91  ✓
```

So the numbers are **right**; the provenance is unreconstructable. A later revision only added the words "pooled across families" to the caption, which makes the mismatch *more* visible, not less. Note also that the same channel's clean false-alarm is quoted on two different denominators across tables (158 in `tab_channels`, 122 in `tab_prevalence`) with no explanation.

**Repair.** One paragraph in §Setup deriving the pool, plus per-corpus rows with matched denominators in `tab_datasets`. A reader who tries to recompute P@1% and fails will suspect curation. (`IMPROVEMENTS` A4.)

---

### 4.12 Remaining findings, in brief

| ID | Finding | Status | Fix |
|---|---|---|---|
| **T11** | **RQ2's premise is a baseline artifact.** "The ungrounded baselines cannot withhold" is true only because the prompt forbids it ("Reply with exactly 'holds' or 'violated'"). A judge abstains trivially via verbalized confidence or self-consistency disagreement — and SC disagreement is already computed for RQ1. RQ2 is the weakest RQ (13% relative AURC gain, a degenerate one-cause abstention table) and a selective-prediction-literate reader will demand the judge's risk–coverage curve. | `unsupported` | Add a selective-judge baseline. Machinery already exists. (`IMPROVEMENTS` C3) |
| **T12** | **ε_arch ≈ 0 is calibrated in the regime that excludes its failure mode.** Measured on the synthesised corpus where the CPG is complete by construction; `cpg/builder.py`'s own docstring says the graph is "*approximate* exactly where Python is dynamic (attribute calls, reflection, dynamic dispatch)". The router then uses w_arch ≈ 1.00 everywhere. | `confounded` | Measure CPG edge precision/recall against a hand-verified oracle on the three real repos; report ε_arch with that caveat. (`IMPROVEMENTS` C5-ii) |
| **T13** | **The structural channel is scoped to `ast.If` statements only** (`_features`: `if not isinstance(node, ast.If): continue`). A ternary `IfExp`, a `while` guard, an `assert`, or dict-dispatch evades it at zero attacker cost. The adaptive-attacker section models exactly two levers (prose cover, trigger leak), concludes they are anti-correlated, and reports joint evasion 0.01 — a third, cheaper lever is outside the model. | `unsupported` | Scope the 0.01 figure explicitly to the two modelled levers; add syntactic-form evasion to Limitations. |
| **T14** | **eq. (2) is undefined when `route(q) ∩ E_N = ∅`** (0/0). The code handles it (`denom == 0 → UNVERIFIABLE`); the paper does not define it. Similarly `regen_majority([])` returns `not_repro`, so a unit whose regenerations all failed is flagged as an **anomaly**. | `repaired in code, undocumented` | One sentence in the definition; one in Limitations. |
| **T15** | **Prop. 1's "upper bound" is asserted, not proved** — and *is* provable. Under positive association of within-unit clause errors (FKG), `P(no flag) ≥ ∏P(no flag_i)`, hence `FA_unit ≤ 1−(1−f)^k`; and since `1−(1−f)^k` is concave in k, Jensen gives a second reason the k̄-plug-in over-estimates. Both match the observed "always from above" behaviour. | `not discharged → repairable` | Add the two-line proof. Converts a hedge into a theorem. |
| **T16** | **Prop. 1 contains an unproved qualitative claim** ("the ranking inverts once k passes the size where the precision gap overtakes the recall gap") and **omits the companion recall law**. Deriving `R_unit = 1−(1−r)(1−f)^{k−1}` completes it — and predicts B1's unit recall as **0.957 vs a measured 0.96**, suggesting the judges' apparent unit-recall advantage is *itself* partly false-positive-driven. **Caveat: both inputs rest on the broken clause labels of T1, so this is a hypothesis to test after T1 is fixed, not a result.** | `not discharged` | Derive the recall law; state the F1 crossover in closed form; test after T1's relabelling. **This is the single biggest available upgrade to the paper's theory.** |
| **T17** | Consistency nits the 181-invariant gate does not catch: "about four per unit" (`experiments.tex:592`) vs k̄ = 4.9 and "≈5" elsewhere · AURC 0.21 (`tab_main` cell) vs 0.206 (prose) vs 0.207 (notes) · `bug?,` still in the abstract and §exp-main · `tab_unit`'s "+differential testing" row uses 40 clean units in a table captioned 41 · 12 uses of "honest/candid/plainly". | `confirmed` | (`IMPROVEMENTS` D2/D4) Half a day. |

---

## 5. The three verdicts the audit passes exist to produce

### 5.1 Model audit — component-novelty verdict

> **Taxonomy row played:** *hybrid / composition*, defended as if it were *a new primitive*.
> **Delta sentence, as the evidence actually supports it:** *Unlike forward LLM-judge conformance checkers, SpecMirror decides each reconstructed clause with a non-model verifier chosen by modality and abstains when none applies, which bounds trusted-clause error by the verifier rather than the judge, and predicts that the clause-vs-unit F1 ranking inverts once per-unit clause count exceeds the judge's false-alarm half-life k\* = ln2/(−ln(1−f)).*
> **Bar met?** For a *composition* contribution: **yes**, once the contribution list is reordered. For the *new-primitive* framing the intro currently uses: **no**.

**The attribution chain, with broken links marked:**

```
claimed novelty     "differential-regeneration grounding with a structural anomaly channel"
      |             ✗ BROKEN — tab_staticquery: the regeneration null "buys nothing measurable"
      |                        over a plain static query; tab_heldout: 0/64 on a held-out family
component           the interaction gate + reliability-weighted routing
      |             ✗ BROKEN (T2, T2b) — the stated soundness property is not the implemented rule
mechanism           "trust rests on a non-model check or on cross-generator agreement"
      |             ✓ holds — and this is the real contribution
prediction          unit-level FA compounds as 1−(1−f)^k; graph invariants stay exact non-locally
      |             ✓ both stated, both testable
ablation            exact Shapley over 2⁴ coalitions
      |             ~ CONFOUNDED (T8) — credit tracks corpus composition
measured gain       unit F1 0.83 vs 0.66–0.76 (HE+); 0.75 vs 0.61–0.66 (MBPP+, CIs separate);
                    architecture 1.00 vs 0.58–0.72 on three real repos
                    ✓ REAL — these two survive every attack in review2.md and in this audit
```

**Rename test:** strip every proposed name — MoGE, panel, altitudes, rungs, groundedness, rescue, native channel — and what remains is *"run cheap deterministic checks where you can, abstain where you can't, and aggregate at the grain you act on."* That is a real and useful finding. It is not five named components.

### 5.2 Theory audit — enabling-novelty verdict

> **Obstruction:** conformance cannot be decided by comparison when the artifact to compare against was never kept, and the obvious substitute (an LLM judging resemblance) has errors correlated with the generator's.
> **Enabling move:** reconstruct the intent *from the code*, then decide each reconstructed clause through a modality that is not a model — so trust is transferred from "does this look right" to "did this execute / does this path exist / did independent generators rebuild it".
> **Separation, in the form the audit asks for:** **execution and graph traversal for what code *does*; independent regeneration for what the prompt *asked*.**

That separation is genuine and correctly attributed (the paper cites reflexion models, CPGs, differential testing, MoE routing, selective prediction as prior art, and claims the *mapping*). **But it is currently formalised in the wrong place.** The paper proves an "elementary soundness bound" that is false as implemented (T2), and states a δ^K decay that measures the wrong event (T6) — while the one statement that *is* both true and load-bearing, Proposition 1, is described in the paper's own related work as "freshman probability" and left half-proved (T15, T16).

**The theory repair is a reallocation, not new mathematics:** demote Observation 1 to a τ-parameterised statement (§4.2b), replace δ^K with the binomial tail (§4.4), and **promote Proposition 1 to the paper's theoretical spine** by proving the upper bound (FKG + Jensen), deriving the companion recall law, and stating the F1 crossover in closed form. That gives one complete, correct, load-bearing result instead of three partial ones.

### 5.3 Algorithm audit — "wow" verdict

> **Barrier:** *who* — forward conformance checkers and LLM judges; *number* — a per-clause false-positive rate f ≈ 0.2, which at k ≈ 5 clauses/unit compounds to a 0.54–0.66 unit false-alarm; *why the obvious fix fails* — self-consistency voting only takes it to 0.53, because a false positive that survives a majority vote still compounds.
> **Move:** decide each clause with a deterministic non-model check and **abstain** rather than guess, driving f to 0.045 (k\* ≈ 15) so the unit-level aggregate stays usable.
> **Kill tests:** *Reduction* — at τ = 0 with no abstention, SpecMirror degenerates to B4 (execution probes), which `tab_methods` shows numerically identical: **state this in the paper**, it proves the knob is real. *Deletion* — remove abstention and the selective claim vanishes: **enabling**. *Barrier* — named above with its constant: **passes**. *Attribution* — every verifier is imported and cited: the contribution is the composition, and the paper must keep saying so. *Instance separation* — the architecture corpus at 120 functions is a clean separating family (1.00 vs 0.67), and the three real repos extend it.

**Guarantee dependency chain:**

```
structural property   "trust requires agreement among routed native experts"
      |               ✗ G2 BROKEN (T2) — the proof's rule ≠ the pseudocode's rule
ideal-oracle rule     min_e ε_e over routed experts
      |               ✗ falsified by machine-checked witness at τ = 0.40
estimator             ε_e measured per expert (tab_eps)
      |               ~ G1 UNSUPPORTED (T12) — ε_arch ≈ 0 calibrated where the CPG cannot fail
sample complexity     δ^K survival of an injected behaviour
      |               ✗ G3/G4 BROKEN (T6) — wrong event; the rule is a majority, not unanimity
implementation        sum(reproduced) >= k/2
      |               ✗ C1/C3 (T3) — not a majority at K=2; the sweep changes the rule
reported numbers      unit F1, unit FA, architecture accuracy, base-rate precision
                      ✓ arithmetically reproduce from their own stated counts (§4.11, checks 1–3, 7)
```

---

## 6. Revision plan — ordered by lift per day

**Tier A — correctness and exposure. Do these before anything else. (~2 days, no compute)**

| # | Action | Finding | Lands in |
|---|---|---|---|
| A1 | Relabel the clause-level tables as unit-label-induced; delete the "judge beats us at clause level" concession from the abstract | T1 | abstract, RQ1 opening, 3 captions |
| A2 | Replace Observation 1 with the τ-parameterised bound; fix "weakest substrate" and the inverted w_arch/w_exec | T2, T2b | `method.tex`, `formulation.tex`, bullet #2 |
| A3 | Replace δ^K with the binomial tail; use it to *explain* the flat K-curve | T6 | `formulation.tex` §4.4, §Sensitivity |
| A4 | Delete B3 (or implement it) and restate the baseline framing honestly | T4 | §Baselines, 3 captions |
| A5 | Fix `regen_majority` to a true majority, re-run the cached 3-row K-sweep, retract "diversity not size" | T3 | `router.py`, §Sensitivity |
| A6 | Add CI-propagated precision columns; soften the abstract's "near 1.0"; switch the behavioural row to the free-form arm | T9 | `tab_prevalence`, abstract, conclusion |
| A7 | Derive the N=484 pool in one paragraph; matched denominators in `tab_datasets` | T11 | §Setup |
| A8 | Name the judge (model, version, prompt, temperature, cost); state that it shares the reconstruction backbone | T7 | §Baselines, §Reproducibility |

**Tier B — the contribution rebuild. This is what actually unblocks the work. (~1 day, no compute)**

| # | Action | Why |
|---|---|---|
| B1 | **Reorder the contribution bullets** to lead with (i) the aggregation law as a *design rule* and (ii) exact non-local architecture on real repos — the two unconditional, replicated wins. Demote the structural channel to "a bounded, prose-robust witness". | `IMPROVEMENTS` C1; this is the change the whole stall was waiting on |
| B2 | **Rewrite the abstract** around those two wins: two declarative sentences, then one scoping sentence, then the mechanism. Cut "honest/candid" to ≤2. Fix `bug?,`. | `IMPROVEMENTS` D1/D2/D4 |
| B3 | **Change the title** to lead with the finding (§2.3, option 1). | consistency with B1 |
| B4 | **Promote Proposition 1**: prove the upper bound (FKG + Jensen), derive the recall law, state the F1 crossover in closed form. | T15, T16 — one complete result beats three partial ones |
| B5 | Add a **Threat model** subsection; scope the 0.01 adaptive-evasion figure to the two modelled levers. | T13, `IMPROVEMENTS` C4 |

**Tier C — the experiments that convert "interesting" into "sound". (~2 days, cached/cheap API)**

| # | Action | Buys |
|---|---|---|
| C1 | **Judge in three prompting regimes × two models**; plot `f`; state the law's scope as `f > 0.1` | Defuses the concurrent-work scoop and turns it into a citation that sharpens the law. **Highest single lift in this document.** |
| C2 | **Selective-judge baseline for RQ2** (verbalized confidence or SC-disagreement threshold) | Repairs the weakest RQ; machinery already written |
| C3 | **Hand-label clause conformance on ~40 buggy units** | Gives T1 a real ground truth; likely turns a conceded loss into a win |
| C4 | **CPG edge precision/recall vs a hand-verified oracle** on the three real repos | Quantifies "up to graph fidelity"; repairs T12 |
| C5 | **Per-slice Shapley** + mixture sensitivity | Repairs T8 |

**Tier D — before finalising**
- Restore `data/runs/*.jsonl` and re-run every emitter end-to-end. **An artifact that cannot be re-derived is an artifact that cannot be defended**, and `review2` could re-derive these earlier while this audit could not.
- Verify the 7 × 2026 preprint citations and record their final bibliographic details/DOIs (`review2` **F-3**).
- Re-run `check_consistency.py` and add invariants for the nits it missed (T17).

---

## 7. Bottom line

The audit's own verdict is more optimistic than `review2`'s was: three of its six new findings (T1, T2, T6) are **strengthening opportunities disguised as defects** — fixing them makes the claims *simpler and better supported*, not weaker. Specifically, T1 means the paper's most-quoted concession ("a strong judge beats us at the clause level") is measuring a broken label and is probably not true; and T16 means the aggregation law can absorb the judges' recall advantage as a *prediction* rather than conceding it as a limitation.

The paper has two replicated, attack-survived results. It should be about those.

---

### Appendix — machine-checked artifacts

- `Paper/reviews/audit-lean/SpecMirrorAudit.lean` — Lean 4.33.0, core only (no Mathlib), **10 theorems, 0 `sorry`, 0 errors**. Fragment 1 falsifies Observation 1's bound under the implemented rule; Fragment 2 shows the majority tail exceeds δ^K by 5.5× at δ=0.4, K=3; Fragment 3 shows `>= k/2` is not a majority at K=2 and that the K-sweep's strictness order is K=1 > K=3 > K=2. *Faithfulness: finite rational arithmetic over the paper's reported constants, scaled and compared by cross-multiplication; these formalise the arithmetic of the decision rules, not the corpus, the models, or any empirical claim.*
- `check_consistency.py` — 181/181 cross-artifact invariants pass.
- Arithmetic falsification script — not distributed; all 7 checks reproduced above inline.
