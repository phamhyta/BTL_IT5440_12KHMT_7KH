"""Paired significance test of the RQ1 unit-level comparison.

Uses ``mcnemar_exact``, ``paired_diff_ci`` and ``holm_bonferroni`` from
``specmirror/metrics/bootstrap.py``. Two methods scored on the SAME units are paired
data, and overlapping bootstrap intervals are not a substitute for testing the paired
difference -- they can overlap while every single unit moves the same way.

This emits, per baseline, the paired comparison against SpecMirror over the units both
methods saw:

  * the two unit-level accuracies and how many units each method wins
  * the two-sided exact McNemar p on the paired per-unit correctness (until Dec 2026
    this was a Wilcoxon signed-rank p, which on binary outcomes is the same comparison
    through a normal approximation; the Wilcoxon p is still printed for reference)
  * the accuracy difference with an exact 95% interval conditional on the discordant
    pairs (replaces Cliff's delta, which on paired binary data only restates it)
  * Holm-Bonferroni adjusted p across the family of baselines, because five
    comparisons against one reference is exactly the situation Holm exists for

Scoring. A unit is FLAGGED when any of its clauses ends in ANOMALY or VIOLATION -- the
two decisive gate cells. ABSTAIN and RESCUE are not flags. A unit is CORRECT when
flagged matches its ground truth, taken from the unit's own label rather than from any
clause, so the broadcast clause label cannot inflate the count. Units are paired by
``unit_id``; a unit missing from either method is dropped from that pair, not imputed.

Zero API calls -- pure post-processing of ``data/runs/rq1_full.jsonl``.

  uv run python -m specmirror.harness.emit_rq1_significance
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from specmirror.metrics import holm_bonferroni, mcnemar_exact, paired_diff_ci, wilcoxon_p
from specmirror.harness._stores import require_stores

STORE = Path("data/runs/rq1_full.jsonl")
OUT = Path("data/runs/tab_rq1_significance.tex")
OUT_PAPER = Path("../Paper/tables/tab_rq1sig.tex")

REFERENCE = "specmirror"
LABEL = {"specmirror": "SpecMirror", "b1": "B1 (judge)", "b2": "B2", "b4": "Exec-only variant",
         "b5": "B3", "b6": "B4"}

# The decisive gate cells. ABSTAIN and RESCUE withhold a verdict and are not flags.
FLAG_OUTCOMES = ("anomaly", "violation")


def unit_is_clean(unit_id: str) -> bool:
    """Ground truth from the UNIT's own name, not from a clause label.

    rq1_full stores one broadcast `gt_holds` per clause; using it to score units would
    let a five-clause unit vote five times on its own label.
    """
    return unit_id.endswith("_clean")


def load(store: Path = STORE) -> dict[str, dict[str, int]]:
    """Return {method: {unit_id: correct}} with correct in {0, 1}."""
    flagged: dict[str, dict[str, bool]] = defaultdict(lambda: defaultdict(bool))
    for line in store.read_text(encoding="utf-8").splitlines() if store.exists() else []:
        if line.strip():
            r = json.loads(line)
            u = flagged[r["method"]]
            u[r["unit_id"]] = u[r["unit_id"]] or (r["outcome"] in FLAG_OUTCOMES)
    if not flagged:
        raise SystemExit(f"no data in {store} -- run run_rq1_full first")
    return {m: {u: int(f != unit_is_clean(u)) for u, f in units.items()}
            for m, units in flagged.items()}


def compare(scores: dict[str, dict[str, int]], reference: str = REFERENCE) -> list[dict]:
    ref = scores[reference]
    rows = []
    for method in sorted(scores):
        if method == reference:
            continue
        other = scores[method]
        units = sorted(set(ref) & set(other))
        a = [ref[u] for u in units]
        b = [other[u] for u in units]
        diff, lo, hi = paired_diff_ci(a, b)
        rows.append({
            "method": method, "n": len(units),
            "acc_ref": sum(a) / len(a) if a else float("nan"),
            "acc_other": sum(b) / len(b) if b else float("nan"),
            "wins_ref": sum(1 for x, y in zip(a, b) if x > y),
            "wins_other": sum(1 for x, y in zip(a, b) if y > x),
            "ties": sum(1 for x, y in zip(a, b) if x == y),
            "p": mcnemar_exact(a, b), "p_wilcoxon": wilcoxon_p(a, b),
            "diff": diff, "diff_lo": lo, "diff_hi": hi,
            "dropped_ref_only": len(set(ref) - set(other)),
            "dropped_other_only": len(set(other) - set(ref)),
        })
    # Holm's family is the comparisons that actually produced a statistic. A
    # comparison with no discordant pair has an UNDEFINED McNemar p, not a large one; feeding NaN to holm_bonferroni sorts undefined and hands
    # it back a small adjusted value that reads as significance it never had.
    defined = [i for i, r in enumerate(rows) if r["p"] == r["p"]]
    adjusted = holm_bonferroni([rows[i]["p"] for i in defined])
    for r in rows:
        r["p_adj"] = float("nan")
    for i, p in zip(defined, adjusted):
        rows[i]["p_adj"] = p
    return rows


def _p(x: float) -> str:
    if x != x:
        return "--"
    return "$<0.001$" if x < 0.001 else f"${x:.3f}$"


def emit(rows: list[dict], reference: str, out: Path = OUT) -> None:
    n = rows[0]["n"] if rows else 0
    any_nan = any(r["p"] != r["p"] for r in rows)
    caption = (
        "\\textbf{Paired significance of the RQ1 unit-level comparison.} Each baseline "
        f"is compared with {LABEL.get(reference, reference)} on the same $n{{=}}{n}$ "
        "units; a unit counts as correct when its flag (any clause ending in "
        "\\textsc{anomaly} or \\textsc{violation}) matches the unit's own label. "
        "That label is the unit's injection status, so accuracies here run $1/69$ above "
        "those implied by \\autoref{tab:unit}, which uses the measured behavioural label: "
        "the two disagree on exactly one unit, an injected mutant whose fault does not "
        "change behaviour and which every method flags. "
        "``wins'' counts units where exactly one method is correct; only these "
        "discordant units carry information, so $p$ is the two-sided exact McNemar "
        "test on them and $p_{\\mathrm{adj}}$ its Holm--Bonferroni adjustment across "
        "this family of comparisons. $\\Delta$ is SpecMirror's accuracy minus the "
        "baseline's, with an exact $95\\%$ interval conditional on the discordant "
        "units. Paired tests are given here because "
        "overlapping bootstrap intervals on two accuracies do not settle whether the "
        "paired difference is real: the same units are scored twice, so the pairing "
        "carries information the marginal intervals discard."
        + (" A dash marks a comparison with no discordant unit, for which the test "
           "is undefined rather than non-significant."
           if any_nan else "")
    )
    lines = [
        "% Paired exact McNemar / accuracy difference for the RQ1 unit-level comparison.",
        "% Generated by specmirror.harness.emit_rq1_significance; do not hand-edit.",
        # full-width: at \\columnwidth the interval column overruns the column and
        # collides with the adjacent body text in the two-column class.
        "\\begin{table*}[tp]",
        "\\centering",
        "\\caption{" + caption + "}",
        "\\label{tab:rq1sig}",
        "\\footnotesize",
        "\\begin{tabular*}{\\textwidth}{@{\\extracolsep{\\fill}}lccccc@{}}",
        "\\toprule",
        "Baseline & acc. & wins (ref/base) & $p$ & $p_{\\mathrm{adj}}$ & $\\Delta$ acc. [95\\% CI] \\\\",
        "\\midrule",
    ]
    for r in rows:
        if r['method'] == 'b4':
            continue  # exec-only ablation variant = SpecMirror's own channel
        lines.append(
            f"{LABEL.get(r['method'], r['method'])} & ${r['acc_other']:.3f}$ & "
            f"{r['wins_ref']}/{r['wins_other']} & {_p(r['p'])} & {_p(r['p_adj'])} & "
            f"${r['diff']:+.3f}$ $[{r['diff_lo']:+.3f},{r['diff_hi']:+.3f}]$ \\\\"
        )
    lines += ["\\bottomrule", "\\end{tabular*}", "\\end{table*}", ""]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {out}")


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--store", type=Path, default=STORE)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--reference", default=REFERENCE)
    ap.add_argument("--paper", action="store_true",
                    help="also write the manuscript float to tables/tab_rq1sig.tex")
    a = ap.parse_args(argv)

    if not require_stores(a.store, how='python -m specmirror.harness.run_rq1_full'):
        return
    scores = load(a.store)
    if a.reference not in scores:
        raise SystemExit(f"reference {a.reference!r} not in store; have {sorted(scores)}")
    rows = compare(scores, a.reference)
    emit(rows, a.reference, a.out)
    if a.paper:
        emit(rows, a.reference, OUT_PAPER)

    ref_acc = rows[0]["acc_ref"] if rows else float("nan")
    print(f"\n  reference {a.reference}: unit accuracy {ref_acc:.3f} over {rows[0]['n']} units\n")
    print(f"  {'baseline':<12}{'acc':>7}{'ref wins':>10}{'base wins':>11}{'ties':>6}"
          f"{'p exact':>10}{'p_adj':>10}{'p wilc.':>10}  diff [95% CI]")
    print("  " + "-" * 86)
    for r in rows:
        pv = "nan" if r["p"] != r["p"] else f"{r['p']:.4f}"
        pa = "nan" if r["p_adj"] != r["p_adj"] else f"{r['p_adj']:.4f}"
        print(f"  {r['method']:<12}{r['acc_other']:>7.3f}{r['wins_ref']:>10}"
              f"{r['wins_other']:>11}{r['ties']:>6}{pv:>10}{pa:>10}"
              f"{r['p_wilcoxon']:>10.4f}  {r['diff']:+.3f} [{r['diff_lo']:+.3f},{r['diff_hi']:+.3f}]")
        if r["dropped_ref_only"] or r["dropped_other_only"]:
            print(f"      unpaired units dropped: {r['dropped_ref_only']} ref-only, "
                  f"{r['dropped_other_only']} baseline-only")


if __name__ == "__main__":
    main()
