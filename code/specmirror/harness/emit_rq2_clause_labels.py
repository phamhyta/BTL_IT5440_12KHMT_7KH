"""Re-score RQ2's risk-coverage against CLAUSE labels instead of unit-broadcast ones.

Writes ``data/runs/tab_rq2_labels.tex``.

Motivation. ``run_rq2_riskcov`` scores ``error = pred_viol != (not holds)`` where
``holds`` is the label of the whole UNIT (``run_pilot._variants`` yields one ``gt_holds``
per variant, not per clause). So every clause of a buggy unit is expected to be called
VIOLATION, and each of the buggy unit's clauses that the audit correctly accepted is
counted as an error. That is the unit-label broadcast artefact RQ1 already exposes in
tab:clausegt, reappearing inside RQ2.

The store keeps only (unit_id, clause_id, gnd, error), not the raw prediction, so the
prediction is recovered exactly by inverting the scoring rule with the unit label:

    error = pred_viol != (not holds)   =>   pred_viol = error XOR (not holds)

The unit label comes from ``rq1_full.jsonl``, which runs the same ``_variants`` over the
same corpus and seed and carries ``gt_holds`` per row (verified: 69/69 units covered,
0 rows disagreeing within a unit). It is NOT taken from the unit-id suffix, because a
``_bug`` variant whose injected fault does not change behaviour keeps ``holds = True``.

Three label regimes are then scored on the same 346 clauses and the same gnd:
  * unit   -- the unit-broadcast rule; reproduces AURC 0.206 / full risk 0.237
  * narrow -- data/labels/clause_gt.jsonl        (clauses of buggy units only)
  * broad  -- data/labels/clause_gt_broad.jsonl
A clause of a unit whose label holds is labelled *holds* in every regime; only clauses
of non-holding units take a clause label (verified: exactly 144 such clauses, and all
144 are labelled in both files).

Also reported: the split of the un-admitted clauses into *refuted* (a verdict of VIOLATION,
which has gnd = 0 yet IS decided) and *unverifiable* (ABSTAIN). Outcomes come from
``measure_stats.jsonl``, which covers the same 346 clause ids with an identical gnd
(verified: 0 disagreements).
"""

from __future__ import annotations

import json
from pathlib import Path

from specmirror.metrics import risk_coverage
from specmirror.metrics.bootstrap import bootstrap_ci
from specmirror.harness._stores import LABELS_HOW, require_stores

RQ2 = Path("data/runs/rq2_riskcov.jsonl")
RQ1 = Path("data/runs/rq1_full.jsonl")
STATS = Path("data/runs/measure_stats.jsonl")
NARROW = Path("data/labels/clause_gt.jsonl")
BROAD = Path("data/labels/clause_gt_broad.jsonl")
OUT = Path("data/runs/tab_rq2_labels.tex")
JSON_OUT = Path("data/runs/rq2_clause_labels.json")

BOOTSTRAP = 10_000
BOOT_SEED = 20260930


def _rows(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


def unit_labels(rq1: list[dict]) -> dict[str, bool]:
    """unit_id -> gt_holds, refusing to guess if a unit disagrees with itself."""
    out: dict[str, bool] = {}
    for r in rq1:
        u, h = r["unit_id"], bool(r["gt_holds"])
        if u in out and out[u] != h:
            raise SystemExit(f"unit {u} carries both gt_holds values in {RQ1}; cannot recover the label")
        out[u] = h
    return out


def clause_labels(p: Path) -> dict[str, bool]:
    return {r["clause_id"]: bool(r["holds"]) for r in _rows(p)}


def score(regime: str, rq2: list[dict], uh: dict[str, bool], cl: dict[str, bool]) -> dict:
    """Recompute risk-coverage under one label regime. Returns the curve plus the
    accepted-clause operating point and its bootstrap CI."""
    items, errs_admitted, missing = [], [], 0
    for r in rq2:
        u, c = r["unit_id"], r["clause_id"]
        if u not in uh:
            missing += 1
            continue
        holds_unit = uh[u]
        pred_viol = bool(r["error"]) != (not holds_unit)  # inverse of the scoring rule
        if regime == "unit" or holds_unit:
            holds = holds_unit
        else:
            if c not in cl:
                missing += 1
                continue
            holds = cl[c]
        err = pred_viol != (not holds)
        items.append((r["gnd"], err))
        if r["gnd"] > 0:  # the accepted (trusted) clauses -- the single operating point
            errs_admitted.append(1.0 if err else 0.0)
    if missing:
        raise SystemExit(f"regime {regime}: {missing} rows could not be labelled; refusing to score a partial join")
    rc = risk_coverage(items)
    pt, lo, hi = bootstrap_ci(errs_admitted, n_resamples=BOOTSTRAP, seed=BOOT_SEED)
    return {
        "regime": regime, "n_clauses": len(items), "aurc": rc["aurc"], "full_risk": rc["full_risk"],
        "n_accepted": len(errs_admitted), "accepted_risk": pt, "accepted_ci": [lo, hi],
        "reduction_vs_unselective": (rc["full_risk"] - rc["aurc"]) / rc["full_risk"] if rc["full_risk"] else float("nan"),
    }


def withheld_split(stats: list[dict], rq2: list[dict]) -> dict:
    """Split the clauses the sweep cannot admit first into refuted vs unverifiable."""
    g2 = {r["clause_id"]: r["gnd"] for r in rq2}
    dis = [r["clause_id"] for r in stats if r["clause_id"] in g2 and r["gnd"] != g2[r["clause_id"]]]
    if dis:
        raise SystemExit(f"{len(dis)} clauses disagree on gnd between {STATS} and {RQ2}; cannot attribute the withheld fraction")
    n = len(stats)
    by = {}
    for r in stats:
        by[r["outcome"]] = by.get(r["outcome"], 0) + 1
    ungrounded = sum(1 for r in stats if r["gnd"] == 0)
    return {
        "n": n, "outcomes": by,
        "trust_frac": by.get("trust", 0) / n,
        "refuted_violation_frac": by.get("violation", 0) / n,
        "unverifiable_abstain_frac": by.get("abstain", 0) / n,
        "ungrounded_n": ungrounded,
        "ungrounded_frac": ungrounded / n,
        "of_ungrounded_refuted": by.get("violation", 0) / ungrounded if ungrounded else float("nan"),
        "of_ungrounded_unverifiable": by.get("abstain", 0) / ungrounded if ungrounded else float("nan"),
    }


def main() -> None:
    if not require_stores(RQ2, RQ1, STATS, NARROW, BROAD, how={
            str(RQ2): 'python -m specmirror.harness.run_rq2_riskcov',
            str(RQ1): 'python -m specmirror.harness.run_rq1_full',
            str(STATS): 'python -m specmirror.harness.run_measure_stats',
            str(NARROW): LABELS_HOW,
            str(BROAD): LABELS_HOW}):
        return
    rq2, rq1, stats = _rows(RQ2), _rows(RQ1), _rows(STATS)
    if not rq2 or not rq1:
        raise SystemExit(f"need {RQ2} and {RQ1}")
    if not stats:
        raise SystemExit(f"need {STATS} for the withheld-fraction split")
    uh = unit_labels(rq1)
    regimes = [
        score("unit", rq2, uh, {}),
        score("narrow", rq2, uh, clause_labels(NARROW)),
        score("broad", rq2, uh, clause_labels(BROAD)),
    ]
    split = withheld_split(stats, rq2)

    rows = "\n".join(
        f"{r['regime']} & {r['n_clauses']} & ${r['aurc']:.3f}$ & ${r['full_risk']:.3f}$ & "
        f"${100 * r['reduction_vs_unselective']:.0f}\\%$ & ${r['accepted_risk']:.3f}$ "
        f"{{\\scriptsize[{r['accepted_ci'][0]:.3f},{r['accepted_ci'][1]:.3f}]}} \\\\"
        for r in regimes
    )
    tex = (
        "% Generated by specmirror.harness.emit_rq2_clause_labels; do not hand-edit.\n"
        f"% Source: {RQ2}, {RQ1} (unit labels), {NARROW}, {BROAD}, {STATS}.\n"
        "\\begin{table}[tbp]\n\\centering\n"
        "\\caption{\\textbf{RQ2 selective risk under three label regimes.} The main-text row is "
        "\\textsf{unit}: the label of the enclosing unit is broadcast to each of its clauses, so a "
        "clause of a buggy unit that the audit correctly accepts counts as an error. \\textsf{narrow} "
        "and \\textsf{broad} score the same $346$ clauses and the same groundedness against the "
        "per-clause labels of \\autoref{tab:clausegt}. Accepted-clause risk is the single operating "
        "point (clauses with $\\gnd>0$), with a $10^4$-resample percentile bootstrap CI.}\n"
        "\\label{tab:rq2labels}\n\\footnotesize\n\\begin{tabular}{lccccc}\n\\toprule\n"
        "Labels & $n$ & AURC$\\downarrow$ & Unselective & Reduction & Accepted-clause risk \\\\\n"
        f"\\midrule\n{rows}\n\\bottomrule\n\\end{{tabular}}\n\\end{{table}}\n"
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(tex, encoding="utf-8")
    JSON_OUT.write_text(json.dumps({"regimes": regimes, "withheld_split": split}, indent=2), encoding="utf-8")

    print(f"wrote {OUT}\nwrote {JSON_OUT}\n")
    print(f"{'regime':8} {'n':>4} {'AURC':>7} {'unsel':>7} {'red%':>6} {'acc.risk':>9} {'CI':>18} {'n_acc':>6}")
    for r in regimes:
        print(f"{r['regime']:8} {r['n_clauses']:>4} {r['aurc']:>7.3f} {r['full_risk']:>7.3f} "
              f"{100 * r['reduction_vs_unselective']:>5.0f}% {r['accepted_risk']:>9.3f} "
              f"[{r['accepted_ci'][0]:.3f},{r['accepted_ci'][1]:.3f}]".ljust(0) + f" {r['n_accepted']:>6}")
    print("\nwithheld / un-admitted split (measure_stats outcomes on the same 346 clauses):")
    print(f"  trust (gnd>0)          {split['outcomes'].get('trust', 0):>4}  {split['trust_frac']:.3f}")
    print(f"  violation (refuted)    {split['outcomes'].get('violation', 0):>4}  {split['refuted_violation_frac']:.3f}"
          f"   <- decided, yet gnd = 0")
    print(f"  abstain (unverifiable) {split['outcomes'].get('abstain', 0):>4}  {split['unverifiable_abstain_frac']:.3f}"
          f"   <- the paper's withheld 0.37")
    print(f"  of the {split['ungrounded_n']} gnd = 0 clauses: {split['of_ungrounded_refuted']:.3f} refuted, "
          f"{split['of_ungrounded_unverifiable']:.3f} unverifiable")


if __name__ == "__main__":
    main()
