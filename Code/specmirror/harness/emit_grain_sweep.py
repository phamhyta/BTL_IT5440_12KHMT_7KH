"""Grain sweep: measured unit false-alarm vs the Theorem 2(a) closed form, across k.

``fig_aggregation`` shows the aggregation law at the single deployment grain
kbar = 4.9. Theorem 2(a) claims more than that: at every grain k the unit-level false
alarm is bounded above by ``1 - (1-f)^k``, with equality only under independence, so
positive association between a unit's clauses can only push the measurement DOWN. A
point ABOVE the curve would falsify that, and is worth its own paragraph.

This regroups the per-clause verdicts in ``data/runs/rq1_full.jsonl`` into artificial
units of size k and recomputes unit false alarm per method at each k.

The k-grid is forced by the data, not chosen
--------------------------------------------
The natural grid would be k = 2, 3, 5, 8, 12. Measured on this store, the largest CLEAN
unit has SEVEN clauses, so k=8 and k=12 have ZERO eligible units. They can only be
reached by pooling clauses across units -- and clauses from different units are far
closer to independent than clauses within one unit, so pooled pseudo-units sit at the
independent limit and would be plotted ABOVE curves fitted to the within-unit f. That
manufactures exactly the falsification of Theorem 2(a) this sweep exists to test for.
The grid therefore stops where the data does. Eligible clean units per k:

    k=2: 40    k=3: 39    k=4: 35    k=5: 29    k=6: 12    k=7: 2    k>=8: 0

k=6 and k=7 are reported when asked for but flagged as underpowered.

Sampling. Pseudo-units are drawn WITHOUT replacement from within a single unit, so
each carries that unit's own clause dependence. Units with fewer than k clauses are
excluded from that k -- never padded, and never merged with another unit. The CI
resamples over UNITS, since clauses inside a unit are not independent.

One subtlety the reader has to be told about, because it moves the comparison in the
DANGEROUS direction. Conditioning on a unit's realised flag count makes the draw
hypergeometric, and a hypergeometric draw from a fixed-composition urn is NEGATIVELY
associated: a unit known to carry exactly one flag in four yields it to a draw of two
with probability 1 - C(3,2)/C(4,2) = 0.500, against the closed form's 1 - 0.75^2 =
0.4375. So the estimator can sit ABOVE the curve from the sampling scheme alone, with
no failure of the theorem. That cuts in the conservative direction -- the finite-population
term inflates the measurement, so it can only make Theorem 2(a) look WORSE than it is,
and a measurement that still lands below the curve is a conservative confirmation. It
does mean a single point above the curve is not by itself evidence, which is why
`violates` requires the whole lower confidence limit to clear the prediction.

Zero API calls -- pure post-processing.

  uv run python -m specmirror.harness.emit_grain_sweep
"""

from __future__ import annotations

import argparse
import json
import random
from collections import defaultdict
from pathlib import Path

from specmirror.harness._stores import require_stores

STORE = Path("data/runs/rq1_full.jsonl")
OUT = Path("data/runs/tab_grainsweep.tex")
POINTS = Path("data/runs/grainsweep_points.json")

DEFAULT_KS = (2, 3, 4, 5)
UNDERPOWERED_BELOW = 20  # eligible units; below this the row is flagged, not hidden
RESAMPLES = 1000
BOOT_SEED = 20260822

FLAG_OUTCOMES = ("anomaly", "violation")
LABEL = {"specmirror": "SpecMirror", "b1": "B1 (judge)", "b2": "B2", "b4": "Exec-only variant",
         "b5": "B3", "b6": "B4"}


def load_clean(store: Path = STORE) -> dict[str, dict[str, list[int]]]:
    """Return {method: {unit_id: [flag per clause]}} over CLEAN units only.

    False alarm is only defined on units with nothing to find, and the unit label is
    taken from the unit's own name rather than the broadcast per-clause `gt_holds`.
    """
    out: dict[str, dict[str, list[int]]] = defaultdict(lambda: defaultdict(list))
    for line in store.read_text(encoding="utf-8").splitlines() if store.exists() else []:
        if line.strip():
            r = json.loads(line)
            if r["unit_id"].endswith("_clean"):
                out[r["method"]][r["unit_id"]].append(
                    1 if r["outcome"] in FLAG_OUTCOMES else 0
                )
    if not out:
        raise SystemExit(f"no data in {store} -- run run_rq1_full first")
    return {m: dict(u) for m, u in out.items()}


def eligible(units: dict[str, list[int]], k: int) -> list[list[int]]:
    return [v for v in units.values() if len(v) >= k]


def measured_fa(units: list[list[int]], k: int, rng: random.Random,
                resamples: int) -> float:
    """Mean over units of P[the k-clause pseudo-unit is flagged].

    For a unit with c clauses of which h are flagged, the exact probability that a
    without-replacement draw of k misses every flag is C(c-h, k) / C(c, k); we take
    the average of the complement over units. Sampling is used only when a unit is
    large enough for the exact term to be worth avoiding -- it is not, at these
    sizes, so the exact form is used throughout and `rng`/`resamples` are unused for
    the point estimate. They drive the CI instead.
    """
    from math import comb
    per_unit = []
    for v in units:
        c, h = len(v), sum(v)
        miss = comb(c - h, k) / comb(c, k) if c - h >= k else 0.0
        per_unit.append(1.0 - miss)
    return sum(per_unit) / len(per_unit) if per_unit else float("nan")


def clause_fa(units: list[list[int]]) -> float:
    """Per-clause false-positive rate f over the same eligible units."""
    n = sum(len(v) for v in units)
    return sum(sum(v) for v in units) / n if n else float("nan")


def sweep(scores: dict[str, dict[str, list[int]]], ks=DEFAULT_KS,
          resamples: int = RESAMPLES, seed: int = BOOT_SEED) -> list[dict]:
    rows = []
    for method in sorted(scores):
        for k in ks:
            units = eligible(scores[method], k)
            if not units:
                rows.append({"method": method, "k": k, "n_units": 0,
                             "measured": float("nan"), "lo": float("nan"),
                             "hi": float("nan"), "f": float("nan"),
                             "predicted": float("nan"), "violates": False,
                             "underpowered": True})
                continue
            rng = random.Random(seed + k)
            m = measured_fa(units, k, rng, resamples)
            f = clause_fa(units)
            pred = 1.0 - (1.0 - f) ** k
            draws = []
            for _ in range(resamples):
                s = [units[rng.randrange(len(units))] for _ in units]
                draws.append(measured_fa(s, k, rng, resamples))
            draws.sort()
            lo, hi = draws[int(0.025 * len(draws))], draws[min(int(0.975 * len(draws)),
                                                              len(draws) - 1)]
            rows.append({
                "method": method, "k": k, "n_units": len(units), "measured": m,
                "lo": lo, "hi": hi, "f": f, "predicted": pred,
                # Theorem 2(a) is an UPPER bound, so only the lower confidence limit
                # exceeding the prediction is evidence against it.
                "violates": bool(lo > pred),
                "underpowered": len(units) < UNDERPOWERED_BELOW,
            })
    return rows


def emit(rows: list[dict], out: Path = OUT) -> None:
    ks = sorted({r["k"] for r in rows})
    viol = [r for r in rows if r["violates"]]
    n_by_k = {k: max((r["n_units"] for r in rows if r["k"] == k), default=0) for k in ks}
    weak = [k for k in ks if n_by_k[k] < UNDERPOWERED_BELOW]

    caption = (
        "\\textbf{Grain sweep: Theorem~2(a) across the whole grain axis.} Measured "
        "unit-level false alarm when a method's clause verdicts are regrouped into "
        "pseudo-units of $k$ clauses drawn without replacement from within one unit, "
        "against the closed form $1-(1-f)^{k}$ evaluated at that method's own measured "
        "clause false-positive rate $f$. Clean units only. The closed form assumes "
        "independent clauses and is therefore an UPPER bound: positive association "
        "within a unit can only move the measurement below it, so only a lower "
        "confidence limit above the curve is evidence against the theorem. Intervals "
        "are $95\\%$ percentile bootstrap resampled over UNITS, not clauses, because "
        "clauses inside a unit share a reconstruction and are not independent. "
        + (f"Measured here: the bound holds at every $k$ and every method. "
           if not viol else
           f"Measured here: {len(viol)} point(s) lie ABOVE the bound -- see the marked "
           "rows; that falsifies the positive-association assumption at those grains. ")
        + "The grid stops at $k{=}"
        + f"{ks[-1]}$ because the largest clean unit in this corpus carries seven "
        "clauses: $k{=}8$ and $k{=}12$ have no eligible units at all, and could only "
        "be reached by pooling clauses ACROSS units, which removes the very dependence "
        "the theorem is about and would manufacture points above the curve."
        + (f" Rows at $k \\in \\{{{', '.join(str(k) for k in weak)}\\}}$ rest on fewer "
           f"than {UNDERPOWERED_BELOW} units and are underpowered." if weak else "")
    )

    lines = [
        "% Grain sweep -- Theorem 2(a) tested across k.",
        "% Generated by specmirror.harness.emit_grain_sweep; do not hand-edit.",
        "\\begin{table}[!h]",
        "\\centering",
        "\\caption{" + caption + "}",
        "\\label{tab:grainsweep}",
        "\\footnotesize",
        "\\begin{tabular}{l" + "c" * len(ks) + "}",
        "\\toprule",
        "Method & " + " & ".join(f"$k{{=}}{k}$" for k in ks) + " \\\\",
        "\\midrule",
    ]
    for method in sorted({r["method"] for r in rows}):
        cells = []
        for k in ks:
            r = next(x for x in rows if x["method"] == method and x["k"] == k)
            if r["measured"] != r["measured"]:
                cells.append("--")
            else:
                mark = "$^{\\ast}$" if r["violates"] else ""
                cells.append(f"${r['measured']:.3f}${mark} / ${r['predicted']:.3f}$")
        lines.append(f"{LABEL.get(method, method)} & " + " & ".join(cells) + " \\\\")
    lines.append("\\midrule")
    lines.append("$n$ units & " + " & ".join(str(n_by_k[k]) for k in ks) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table}", ""]

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")
    POINTS.write_text(json.dumps({"rows": rows}, indent=1), encoding="utf-8")
    print(f"wrote {out} and {POINTS}")


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--store", type=Path, default=STORE)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--k", type=int, nargs="+", default=list(DEFAULT_KS),
                    help="grain sizes to sweep (default: 2 3 4 5)")
    ap.add_argument("--resamples", type=int, default=RESAMPLES)
    a = ap.parse_args(argv)

    if not require_stores(a.store, how='python -m specmirror.harness.run_rq1_full'):
        return
    scores = load_clean(a.store)
    rows = sweep(scores, tuple(a.k), a.resamples)
    emit(rows, a.out)

    print(f"\n  {'method':<12}{'k':>3}{'n':>5}{'f':>8}{'measured':>10}"
          f"{'95% CI':>18}{'predicted':>11}   Thm 2(a)")
    print("  " + "-" * 76)
    for r in rows:
        if r["measured"] != r["measured"]:
            print(f"  {r['method']:<12}{r['k']:>3}{r['n_units']:>5}   no eligible units")
            continue
        ci = f"[{r['lo']:.3f},{r['hi']:.3f}]"
        verdict = "ABOVE BOUND" if r["violates"] else "holds"
        weak = "  (underpowered)" if r["underpowered"] else ""
        print(f"  {r['method']:<12}{r['k']:>3}{r['n_units']:>5}{r['f']:>8.3f}"
              f"{r['measured']:>10.3f}{ci:>18}{r['predicted']:>11.3f}   {verdict}{weak}")
    n_viol = sum(1 for r in rows if r["violates"])
    print(f"\n  VERDICT: {'Theorem 2(a) holds at every measured grain.' if not n_viol else f'{n_viol} point(s) ABOVE the bound -- investigate before publishing.'}")


if __name__ == "__main__":
    main()
