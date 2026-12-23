"""Emit the judge's (eps, beta) frontier table from ``data/runs/judge_frontier.jsonl``.

This is the reporting half of ``run_judge_frontier.py``; the definitions are
imported from that module rather than restated, so the table cannot drift from the
harness that produced the data:

  eps  = P[judge says holds    | clause NOT satisfied]   (acceptance error)
  beta = P[judge says violated | clause satisfied]       (refutation error / false alarm)

A (model, regime) point is admissible iff ``beta <= budget`` (no target is placed on eps),
where ``budget = 1 - (1 - alpha*)**(1/kbar)`` is Proposition 3's per-clause refutation budget.
One admissible point falsifies Proposition 4(c) on this corpus.

The grain kbar is measured, not assumed: it is the mean clause count of the conforming
functions this store holds (``conforming_units``), about 5.2. The harness was designed with
the 4.9 of the 69-unit RQ1 sample (``run_judge_frontier.KBAR``), which is a different and
smaller set; comparing this table's beta with that set's budget understated the gap.

Output location: the fragment lands next to its source data in ``data/runs/``, not in
``Paper/tables/``, as ``emit_rq4_shapley --per-slice`` does.

Intervals (no interval may collapse on a zero count)
----------------------------------------------------
beta is a proportion of Bernoulli clause outcomes. The percentile bootstrap used
elsewhere in the paper degenerates to ``[0, 0]`` when a regime flags nothing at all --
which is exactly what the ``explain`` regime is predicted to do, and exactly the row a
reader must not read as "beta is known to be zero". Rows with ``0/n`` therefore carry the
Clopper-Pearson exact interval instead, and are flagged in the table so the switch is
visible rather than silent. Non-zero rows keep the bootstrap, for comparability with the
rest of the paper.

A partially written store is expected: the harness checkpoints per (model, regime, unit)
and may still be running. Every row prints the n it actually used and a missing
(model, regime) cell is skipped, never faked.

  uv run python -m specmirror.harness.emit_judge_frontier
"""

from __future__ import annotations

import json
from pathlib import Path

from scipy import stats

from specmirror.harness.run_judge_frontier import ALPHA_STAR, STORE
from specmirror.metrics.bootstrap import bootstrap_ci
from specmirror.harness._stores import require_stores

OUT = Path("data/runs/tab_frontier.tex")
POINTS = Path("data/runs/frontier_points.json")

REGIME_ORDER = ("oneword", "explain", "selfconsistency")
REGIME_LABEL = {
    "oneword": "one-word",
    "explain": "explain-then-verdict",
    "selfconsistency": "self-consistency ($K{=}3$)",
}
MODEL_LABEL = {"deepseek": "DeepSeek-V3", "gpt4omini": "GPT-4o-mini"}
MODEL_ORDER = ("deepseek", "gpt4omini")
CI_ALPHA = 0.05

VERDICT_FALSIFIED = "Theorem 4(c) FALSIFIED on this corpus -- a regime is admissible."
VERDICT_CONSISTENT = "consistent with Theorem 4(c): no tested regime is admissible."


def _load(store: Path = STORE) -> dict:
    """Return {(model, regime): [record, ...]} from the (possibly partial) store."""
    if not store.exists():
        raise SystemExit(f"no data in {store} -- run run_judge_frontier first")
    rows: dict[tuple[str, str], list[dict]] = {}
    for line in store.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            rows.setdefault((r["model"], r["regime"]), []).append(r)
    if not rows:
        raise SystemExit(f"{store} is empty -- run run_judge_frontier first")
    return rows


def conforming_units(rs: list[dict]) -> int:
    """Functions behind the satisfied-clause rows of one (model, regime) cell.

    The store names a unit by its function name, and six HumanEval+ names belong to two
    tasks each, so counting names undercounts functions. Rows are appended one function at
    a time, so a clause id that comes round again under a name starts the second function;
    a clause added later by a resumed run carries a new id and stays with its function.
    """
    seen: dict[str, set[str]] = {}
    n = 0
    for r in rs:
        if not r["gt_holds"]:
            continue
        ids = seen.get(r["unit_id"])
        if ids is None or r["clause_id"] in ids:
            ids = seen[r["unit_id"]] = set()
            n += 1
        ids.add(r["clause_id"])
    return n


def budget(kbar: float, alpha: float = ALPHA_STAR) -> float:
    """Proposition 3(ii): the clause rate that keeps a unit of ``kbar`` clauses within alpha."""
    return 1.0 - (1.0 - alpha) ** (1.0 / kbar)


def beta_interval(flags: list[int]) -> tuple[float, float, str]:
    """95% interval for beta, plus the name of the method that produced it.

    Returns Clopper-Pearson on an all-zero (or all-one) sample, where the percentile
    bootstrap has no variation to resample and would report a zero-width interval that
    overstates what n observations can establish. ``stats.beta.ppf`` is the standard
    exact-binomial form: lo = B^-1(a/2; k, n-k+1), hi = B^-1(1-a/2; k+1, n-k).
    """
    n = len(flags)
    if n == 0:
        return float("nan"), float("nan"), "none"
    k = sum(flags)
    if k == 0 or k == n:
        lo = 0.0 if k == 0 else float(stats.beta.ppf(CI_ALPHA / 2, k, n - k + 1))
        hi = 1.0 if k == n else float(stats.beta.ppf(1 - CI_ALPHA / 2, k + 1, n - k))
        return lo, hi, "clopper-pearson"
    _pt, lo, hi = bootstrap_ci(flags, alpha=CI_ALPHA)
    return lo, hi, "bootstrap"


def frontier(rows: dict) -> list[dict]:
    """One point per (model, regime) present in the store, in narrative order."""
    points = []
    for model in MODEL_ORDER:
        for regime in REGIME_ORDER:
            rs = rows.get((model, regime))
            if not rs:
                continue
            pos = [r for r in rs if r["gt_holds"]]
            neg = [r for r in rs if not r["gt_holds"]]
            eps = (sum(0 if r["flagged_violated"] else 1 for r in neg) / len(neg)
                   if neg else float("nan"))
            flags = [1 if r["flagged_violated"] else 0 for r in pos]
            beta = sum(flags) / len(flags) if flags else float("nan")
            lo, hi, ci = beta_interval(flags)
            units = conforming_units(rs)
            kbar = len(pos) / units if units else float("nan")
            points.append({
                "model": model, "regime": regime, "eps": eps, "beta": beta,
                "beta_lo": lo, "beta_hi": hi, "ci": ci,
                "n_pos": len(pos), "n_neg": len(neg), "n": len(rs),
                "units_sat": units, "kbar": kbar, "budget": budget(kbar),
                "admissible": bool(beta <= budget(kbar)),  # the beta budget only
            })
    return points


def grains(points: list[dict]) -> dict[str, dict]:
    """One grain per judge: the regimes of a judge score the same clauses."""
    return {p["model"]: p for p in reversed(points)}


def _span(values: list[float], digits: int) -> str:
    """``0.0202``, or ``0.0198$--$0.0202`` when the judges' values differ at that precision."""
    shown = sorted({f"{v:.{digits}f}" for v in values})
    return shown[0] if len(shown) == 1 else f"{shown[0]}$--${shown[-1]}"


def _tex(points: list[dict]) -> str:
    has_exact = any(p["ci"] == "clopper-pearson" for p in points)
    g = [grains(points)[m] for m in MODEL_ORDER if m in grains(points)]
    counts = ", ".join(f"${p['n_pos']}$ over ${p['units_sat']}$ for {MODEL_LABEL[p['model']]}"
                       for p in g)

    caption = (
        "\\textbf{The judge's $(\\varepsilon,\\beta)$ frontier (measured).} "
        "Per-clause $\\varepsilon=\\Pr[\\text{holds}\\mid\\neg\\text{sat}]$ and "
        "$\\beta=\\Pr[\\text{violated}\\mid\\text{sat}]$, "
        + ("with $95\\%$ bootstrap intervals on $\\beta$ (exact Clopper--Pearson limits on rows "
           "marked $\\dagger$, where $\\beta=0/n$). "
           if has_exact else
           "with $95\\%$ bootstrap intervals on $\\beta$. ")
        + f"A point is \\emph{{admissible}} iff $\\beta\\le{_span([p['budget'] for p in g], 4)}$, "
        f"the budget of \\autoref{{thm:budget}}(ii) at $\\alpha^\\star{{=}}{ALPHA_STAR:.2f}$ and the "
        f"grain of the conforming functions judged here, $\\bar k{{=}}{_span([p['kbar'] for p in g], 1)}$ "
        f"(satisfied clauses over functions: {counts}). The corpus is the HumanEval+ conformance "
        "units, audited as written. Unit-level labels make $\\varepsilon$ an upper bound on the "
        "true acceptance error, and mean these rates are not comparable clause-for-clause with the "
        "per-clause label regimes of \\autoref{tab:clausegt}."
    )

    lines = [
        "% Judge (eps, beta) frontier -- measured against the Theorem 3 budget.",
        "% Generated by specmirror.harness.emit_judge_frontier; do not hand-edit.",
        "\\begin{table}[!h]",
        "\\centering",
        "\\caption{" + caption + "}",
        "\\label{tab:frontier}",
        "\\footnotesize",
        "\\begin{tabular}{llrrrcc}",
        "\\toprule",
        "Judge & Regime & $n_{\\text{sat}}$ & $n_{\\neg\\text{sat}}$ & $\\varepsilon$ "
        "& $\\beta$ [95\\% CI] & Admissible? \\\\",
        "\\midrule",
    ]
    prev_model = None
    for p in points:
        if prev_model is not None and p["model"] != prev_model:
            lines.append("\\midrule")
        head = MODEL_LABEL.get(p["model"], p["model"]) if p["model"] != prev_model else ""
        prev_model = p["model"]
        dag = "$^\\dagger$" if p["ci"] == "clopper-pearson" else ""
        beta_cell = f"${p['beta']:.3f}${dag} $[{p['beta_lo']:.3f},{p['beta_hi']:.3f}]$"
        adm = "\\textbf{YES}" if p["admissible"] else "no"
        lines.append(
            f"{head} & {REGIME_LABEL.get(p['regime'], p['regime'])} & {p['n_pos']} & "
            f"{p['n_neg']} & ${p['eps']:.3f}$ & {beta_cell} & {adm} \\\\"
        )
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table}", ""]
    return "\n".join(lines)


def main() -> None:
    if not require_stores(STORE, how='python -m specmirror.harness.run_judge_frontier'):
        return
    rows = _load()
    points = frontier(rows)
    if not points:
        raise SystemExit(f"{STORE} holds no recognised (model, regime) cell")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(_tex(points), encoding="utf-8")
    n_records = sum(len(v) for v in rows.values())
    POINTS.write_text(
        json.dumps({"alpha_star": ALPHA_STAR,
                    "grain": {m: {"n_sat": p["n_pos"], "units_sat": p["units_sat"],
                                  "kbar": p["kbar"], "budget": p["budget"]}
                              for m, p in grains(points).items()},
                    "n_records": n_records, "points": points}, indent=1),
        encoding="utf-8",
    )
    print(f"wrote {OUT}  ({n_records} store records)")

    print(f"\nadmissible region (Prop. 3): beta <= budget at alpha*={ALPHA_STAR} and the measured grain")
    for m, p in grains(points).items():
        print(f"  {m:<12}{p['n_pos']} satisfied clauses / {p['units_sat']} conforming functions: "
              f"kbar={p['kbar']:.3f}, budget={p['budget']:.4f}")
    print(f"\n{'model':<12}{'regime':<18}{'n_sat':>7}{'n_neg':>7}{'eps':>8}{'beta':>8}"
          f"{'beta 95% CI':>18}{'interval':>17}{'x budget':>10}{'admissible?':>13}")
    print("-" * 118)
    for p in points:
        ci = f"[{p['beta_lo']:.3f},{p['beta_hi']:.3f}]"
        print(f"{p['model']:<12}{p['regime']:<18}{p['n_pos']:>7}{p['n_neg']:>7}"
              f"{p['eps']:>8.3f}{p['beta']:>8.3f}{ci:>18}{p['ci']:>17}"
              f"{p['beta'] / p['budget']:>10.2f}{('YES' if p['admissible'] else 'no'):>13}")
    print("\nVERDICT:", VERDICT_FALSIFIED if any(p["admissible"] for p in points)
          else VERDICT_CONSISTENT)


if __name__ == "__main__":
    main()
