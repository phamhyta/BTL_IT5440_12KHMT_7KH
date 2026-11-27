"""Test Theorem 2(b), the unit-recall law, with m measured rather than assumed.

The law says a unit is caught when the method flags at least one of its clauses:

    R_unit = 1 - (1 - r)^m (1 - f)^(K - m)

for a unit of K clauses of which m are genuinely violated, where r is the method's
per-clause recall on violated clauses and f its per-clause false-alarm rate. The paper
quotes a prediction of 0.957 against a measured 0.96 for B1, obtained by substituting
r = 0.88, f = 0.23, kbar = 4.9 and **m = 1**.

m = 1 is an implicit assumption: it is visible only as the single `(1-r)` factor and
the `kbar - 1` exponent in the displayed formula. Under the labels the paper
actually has, every clause of a buggy unit is marked violated, so m = K and the law
collapses to 1 - (1-r)^K, which predicts ~0.999. The quoted 0.957 therefore rests on an
m the paper's own data cannot supply.

Real clause labels supply m: it becomes the count of clauses a unit genuinely violates,
measured per unit. This module evaluates the law three ways so the reader can see what
each assumption is worth:

  per-unit    the law applied to each unit with ITS OWN K and m, then averaged. This is
              the faithful form -- m varies a lot across units and the law is nonlinear,
              so plugging a mean m is not the same as averaging the predictions.
  plug-in     the paper's single-point form at the mean K and mean m.
  m=1         the single-point substitution m = 1, kept for comparison.

r and f are re-estimated from the same real labels, on their own denominators: r over
clauses that genuinely fail, f over clauses that genuinely hold. Under the induced
labels these denominators are wrong -- every clause of a buggy unit counts as violated,
so f is estimated on clean units alone.

  uv run python -m specmirror.harness.emit_recall_law --labels data/labels/clause_gt.jsonl
"""

from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path

from specmirror.harness._stores import LABELS_HOW, require_stores

STORE = Path("data/runs/rq1_full.jsonl")
LABELS = Path("data/labels/clause_gt.jsonl")
OUT = Path("data/runs/tab_recall_law.tex")

METHOD_LABEL = [
    ("specmirror", "\\textbf{SpecMirror}"), ("b1", "B1 (LLM judge)"),
    ("b2", "B2 (gen-review)"), ("b4", "Exec-only variant"),
    ("b5", "B3 (spec-lift)"), ("b6", "B4 (req-conf)"),
]


def law(r: float, f: float, m: int, k: int) -> float:
    """1 - (1-r)^m (1-f)^(K-m). With m = 0 the unit has nothing to catch."""
    if m <= 0:
        return 1.0 - (1.0 - f) ** k          # only a false alarm can flag it
    return 1.0 - (1.0 - r) ** m * (1.0 - f) ** max(k - m, 0)


def analyse(store: Path, labels: dict[str, bool]) -> dict:
    rows: dict[str, list[dict]] = defaultdict(list)
    for line in store.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rec = json.loads(line)
            rows[rec["method"]].append(rec)

    def holds(rec) -> bool:
        return labels.get(rec["clause_id"], rec["gt_holds"])

    out = {}
    for method, rs in rows.items():
        flagged = lambda rec: rec["outcome"] == "violation"   # noqa: E731
        viol = [x for x in rs if not holds(x)]
        sat = [x for x in rs if holds(x)]
        r = sum(1 for x in viol if flagged(x)) / len(viol) if viol else math.nan
        f = sum(1 for x in sat if flagged(x)) / len(sat) if sat else math.nan

        by_unit: dict[str, list[dict]] = defaultdict(list)
        for x in rs:
            by_unit[x["unit_id"]].append(x)
        buggy = {u: cs for u, cs in by_unit.items() if any(not holds(c) for c in cs)}

        preds, meas, ms, ks = [], [], [], []
        for u, cs in buggy.items():
            m = sum(1 for c in cs if not holds(c))
            k = len(cs)
            ms.append(m)
            ks.append(k)
            preds.append(law(r, f, m, k))
            meas.append(1.0 if any(flagged(c) for c in cs) else 0.0)
        mbar = sum(ms) / len(ms) if ms else math.nan
        kbar = sum(ks) / len(ks) if ks else math.nan
        out[method] = {
            "r": r, "f": f, "m_mean": mbar, "k_mean": kbar, "n_units": len(buggy),
            "measured": sum(meas) / len(meas) if meas else math.nan,
            "per_unit": sum(preds) / len(preds) if preds else math.nan,
            "plug_in": law(r, f, round(mbar), round(kbar)) if ms else math.nan,
            "m1": law(r, f, 1, round(kbar)) if ms else math.nan,
        }
    return out


def emit(res: dict, out: Path, label_kind: str) -> None:
    caption = (
        "\\textbf{Unit-recall law (\\autoref{thm:grain}b) with $m$ measured.} $r$ and "
        "$f$ are each method's per-clause recall on genuinely violated clauses and "
        "false alarm on satisfied ones, estimated on their own denominators under "
        f"{label_kind} clause labels. ``per-unit'' applies "
        "$1-(1-r)^{m}(1-f)^{K-m}$ to every buggy unit with its own $K$ and $m$ and "
        "averages the predictions; ``plug-in'' evaluates it once at the mean $K$ and "
        "mean $m$; ``$m{=}1$'' is the single-point substitution. The law "
        "is nonlinear in $m$, so the three are not interchangeable, and $m{=}1$ is an "
        "assumption the corpus does not support: the measured $m$ is reported beside "
        "it."
    )
    lines = [
        "% Unit-recall law with measured m -- Theorem 2(b).",
        "% Generated by specmirror.harness.emit_recall_law; do not hand-edit.",
        "\\begin{table}[!h]", "\\centering", "\\caption{" + caption + "}",
        "\\label{tab:recalllaw}", "\\footnotesize",
        "\\begin{tabular}{lccccccc}", "\\toprule",
        "Method & $r$ & $f$ & $\\bar m$ & measured & per-unit & plug-in & $m{=}1$ \\\\",
        "\\midrule",
    ]
    for key, lab in METHOD_LABEL:
        s = res.get(key)
        if not s:
            continue
        lines.append(
            f"{lab} & ${s['r']:.2f}$ & ${s['f']:.2f}$ & ${s['m_mean']:.1f}$ & "
            f"${s['measured']:.3f}$ & ${s['per_unit']:.3f}$ & ${s['plug_in']:.3f}$ & "
            f"${s['m1']:.3f}$ \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table}", ""]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {out}")


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--store", type=Path, default=STORE)
    ap.add_argument("--labels", type=Path, default=LABELS)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--induced", action="store_true",
                    help="ignore the label file and use the broadcast unit labels")
    a = ap.parse_args(argv)

    needed = [a.store] + ([] if a.induced else [a.labels])
    if not require_stores(*needed, how={str(a.store): 'python -m specmirror.harness.run_rq1_full',
                                         str(a.labels): LABELS_HOW}):
        return
    labels: dict[str, bool] = {}
    kind = "induced (broadcast unit)"
    if not a.induced:
        if not a.labels.exists():
            raise SystemExit(f"no labels at {a.labels} -- run the labelling pass first")
        for line in a.labels.read_text().splitlines():
            if line.strip():
                rec = json.loads(line)
                labels[rec["clause_id"]] = bool(rec["holds"])
        kind = "real per-clause"

    res = analyse(a.store, labels)
    emit(res, a.out, kind)

    print(f"\n  labels: {kind}   ({len(labels)} clauses relabelled)\n")
    print(f"  {'method':<12}{'r':>7}{'f':>7}{'m_bar':>8}{'k_bar':>7}{'units':>7}"
          f"{'measured':>10}{'per-unit':>10}{'plug-in':>9}{'m=1':>8}")
    print("  " + "-" * 85)
    for key, _ in METHOD_LABEL:
        s = res.get(key)
        if not s:
            continue
        print(f"  {key:<12}{s['r']:>7.3f}{s['f']:>7.3f}{s['m_mean']:>8.2f}"
              f"{s['k_mean']:>7.2f}{s['n_units']:>7}{s['measured']:>10.3f}"
              f"{s['per_unit']:>10.3f}{s['plug_in']:>9.3f}{s['m1']:>8.3f}")
    errs = [(k, abs(s["per_unit"] - s["measured"])) for k, s in res.items()
            if s["measured"] == s["measured"]]
    if errs:
        worst = max(errs, key=lambda t: t[1])
        print(f"\n  largest |per-unit prediction - measured|: {worst[0]} "
              f"{worst[1]:.3f} over {len(errs)} methods")


if __name__ == "__main__":
    main()
