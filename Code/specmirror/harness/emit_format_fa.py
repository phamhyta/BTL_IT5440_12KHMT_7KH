"""False alarms on conforming units under two source layouts, for all five methods.

The unit false alarm of Table 4 was measured on code in the layout it was written in. The
same tasks were also audited after ``ast.unparse`` re-printed every function in one uniform
layout (docstrings kept), and after docstrings were stripped. This script reports, for each
condition and method, on the conforming units only:

* the clause false-alarm rate ``f`` (flags / clauses), with a 95% interval that resamples
  UNITS, since the clauses of one unit are not independent;
* the mean number of clauses per unit, which differs by condition because reconstruction
  runs on different source text;
* the unit false alarm (units with at least one flag / units), with a 95% bootstrap interval
  over units, the method used for Table 4;
* the grain law ``1 - (1-f)^kbar`` at the measured ``f``.

Two unit sets are used. "matched" is the 69 units of the reported sample, so the layouts are
compared on the same functions. "all" is every unit a condition's store holds for all five
methods (168 re-printed, 145 without docstrings). Clause ids are not matched across
conditions: reconstruction yields different clauses from different text.

Ground truth: a unit is conforming when none of its clauses has ``gt_holds`` false, which on
these stores equals the injection record used by ``emit_unit_tables``. No model calls.

  python -m specmirror.harness.emit_format_fa
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from specmirror.harness._stores import require_stores
from specmirror.metrics.bootstrap import bootstrap_ci

STORES = {
    "original": Path("data/runs/rq1_full.jsonl"),
    "reprinted": Path("data/runs/rq1_full_humaneval_plus_reparsed.jsonl"),
    "nodoc": Path("data/runs/rq1_full_humaneval_plus_nodoc.jsonl"),
}
OUT = Path("../Paper/tables/tab_formatfa.tex")
OUT_FULL = Path("../Paper/tables/tab_formatfa_full.tex")
FLAG = ("violation", "anomaly")
RESAMPLES = 10_000
SEED = 0
# b4 (the execution-only variant) is omitted: on these stores it returns SpecMirror's verdicts.
METHODS = (("specmirror", r"\textbf{\toolname{}}"), ("b1", "B1"), ("b2", "B2"), ("b5", "B3"),
           ("b6", "B4"))
# (key, store, unit set, label in the full table)
CONDITIONS = (
    ("original", "original", "matched", "As written"),
    ("reprinted", "reprinted", "matched", "Re-printed, the same units"),
    ("reprinted_all", "reprinted", "all", "Re-printed, every unit re-run"),
    ("nodoc", "nodoc", "matched", "Docstrings stripped, the same units"),
    ("nodoc_all", "nodoc", "all", "Docstrings stripped, every unit re-run"),
)

Units = dict[str, tuple[bool, list[int]]]


def load(store: Path) -> dict[str, Units]:
    """{method: {unit: (is_bug, [flag per clause])}}."""
    out: dict[str, Units] = defaultdict(dict)
    for line in store.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            bug, flags = out[r["method"]].get(r["unit_id"], (False, []))
            out[r["method"]][r["unit_id"]] = (bug or not r["gt_holds"],
                                              flags + [int(r["outcome"] in FLAG)])
    return dict(out)


def shared_units(by_method: dict[str, Units]) -> set[str]:
    """Units every reported method has verdicts for."""
    return set.intersection(*(set(by_method[m]) for m, _ in METHODS))


def clause_rate_ci(clean: list[list[int]], resamples: int = RESAMPLES, seed: int = SEED
                   ) -> tuple[float, float]:
    """95% percentile interval of flags / clauses, resampling whole units."""
    flags = np.array([sum(c) for c in clean], dtype=float)
    sizes = np.array([len(c) for c in clean], dtype=float)
    idx = np.random.default_rng(seed).integers(0, len(clean), size=(resamples, len(clean)))
    boot = flags[idx].sum(axis=1) / sizes[idx].sum(axis=1)
    return float(np.quantile(boot, 0.025)), float(np.quantile(boot, 0.975))


def measure(units: Units, keep: set[str], resamples: int = RESAMPLES) -> dict:
    """False-alarm figures of one method over the conforming units in ``keep``."""
    clean = [flags for u, (bug, flags) in sorted(units.items()) if u in keep and not bug]
    hit = [int(any(c)) for c in clean]
    n_clauses, n_flags = sum(map(len, clean)), sum(map(sum, clean))
    f, kbar = n_flags / n_clauses, n_clauses / len(clean)
    _, lo, hi = bootstrap_ci(hit, n_resamples=resamples, seed=SEED)
    return {"units": len(clean), "alarms": sum(hit), "fa": sum(hit) / len(clean), "fa_ci": (lo, hi),
            "clauses": n_clauses, "flags": n_flags, "f": f,
            "f_ci": clause_rate_ci(clean, resamples), "kbar": kbar, "law": 1 - (1 - f) ** kbar}


def analyse(stores: dict[str, dict[str, Units]], resamples: int = RESAMPLES) -> dict[str, dict]:
    """{condition: {method: figures}}; ``stores`` maps a store name to its loaded verdicts."""
    matched = shared_units(stores["original"])
    out = {}
    for key, store, which, _ in CONDITIONS:
        keep = shared_units(stores[store])
        if which == "matched":
            keep &= matched
        out[key] = {m: measure(stores[store][m], keep, resamples) for m, _ in METHODS}
    return out


def _ci(lo: float, hi: float, digits: int = 2) -> str:
    return "{\\scriptsize[%s,%s]}" % tuple(f"{x:.{digits}f}".lstrip("0") or "0" for x in (lo, hi))


def table_main(res: dict[str, dict]) -> str:
    a, b = res["original"], res["reprinted"]
    ka, kb = a["specmirror"], b["specmirror"]
    out = [
        "% Generated by specmirror.harness.emit_format_fa; do not hand-edit.",
        "\\begin{table}[tbp]", "\\centering",
        "\\caption{\\textbf{False alarms on the same conforming functions under two layouts.} "
        f"The ${ka['units']}$ conforming units of \\autoref{{tab:unit}}, audited as written and "
        "after \\texttt{ast.unparse} re-printed them (docstrings kept). $f$: clause false-alarm "
        "rate; unit FA: share of units with at least one flag, with a $95\\%$ bootstrap interval "
        "over units. Reconstruction runs on each version, so the clause sets differ: "
        f"${ka['clauses']}$ clauses as written, ${kb['clauses']}$ re-printed.}}",
        "\\label{tab:formatfa}", "\\footnotesize", "\\setlength{\\tabcolsep}{2pt}",
        "\\begin{tabular*}{\\columnwidth}{@{\\extracolsep{\\fill}} l c c c c @{}}", "\\toprule",
        f" & \\multicolumn{{2}}{{c}}{{As written ($\\bar k{{=}}{ka['kbar']:.2f}$)}} & "
        f"\\multicolumn{{2}}{{c}}{{Re-printed ($\\bar k{{=}}{kb['kbar']:.2f}$)}} \\\\",
        "\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}",
        "Method & $f$ & Unit FA$\\downarrow$ & $f$ & Unit FA$\\downarrow$ \\\\", "\\midrule",
    ]
    for m, label in METHODS:
        out.append(f"{label} & " + " & ".join(
            f"${r[m]['f']:.3f}$ & ${r[m]['fa']:.2f}$ {_ci(*r[m]['fa_ci'])}" for r in (a, b))
            + " \\\\")
    return "\n".join(out + ["\\bottomrule", "\\end{tabular*}", "\\end{table}", ""])


def table_full(res: dict[str, dict]) -> str:
    out = [
        "% Generated by specmirror.harness.emit_format_fa; do not hand-edit.",
        "\\begin{table*}[tp]", "\\centering",
        "\\caption{\\textbf{False alarms on conforming units, by source layout.} Flags and "
        "clauses are counted on conforming units only. $f$: clause false-alarm rate, with a "
        "$95\\%$ interval that resamples units; unit FA: units with at least one flag, with a "
        "$95\\%$ bootstrap interval over units; law: $1-(1-f)^{\\bar k}$ at the measured $f$. "
        "``The same units'' are the conforming units of the reported sample; ``every unit "
        "re-run'' adds the units only the re-run corpus holds. Clause sets differ between "
        "conditions because reconstruction runs on each version of the source. The "
        "execution-only variant is omitted: its verdicts equal \\toolname{}'s.}",
        "\\label{tab:formatfafull}", "\\footnotesize", "\\setlength{\\tabcolsep}{4pt}",
        "\\begin{tabular*}{\\textwidth}{@{\\extracolsep{\\fill}} l c c c c c @{}}", "\\toprule",
        "Method & flags / clauses & $f$ & alarms / units & Unit FA$\\downarrow$ & law \\\\",
    ]
    for key, _, _, label in CONDITIONS:
        a = res[key]["specmirror"]
        out += ["\\midrule", f"\\multicolumn{{6}}{{@{{}}l}}{{\\emph{{{label}}}: ${a['units']}$ "
                f"conforming units, ${a['clauses']}$ clauses, $\\bar k{{=}}{a['kbar']:.2f}$}} \\\\"]
        for m, name in METHODS:
            r = res[key][m]
            out.append(f"{name} & ${r['flags']}/{r['clauses']}$ & ${r['f']:.3f}$ "
                       f"{_ci(*r['f_ci'], digits=3)} & ${r['alarms']}/{r['units']}$ & "
                       f"${r['fa']:.3f}$ {_ci(*r['fa_ci'])} & ${r['law']:.3f}$ \\\\")
    return "\n".join(out + ["\\bottomrule", "\\end{tabular*}", "\\end{table*}", ""])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--out-full", type=Path, default=OUT_FULL)
    a = ap.parse_args()
    if not require_stores(*STORES.values(), how={
            str(STORES["original"]): "python -m specmirror.harness.run_rq1_full",
            str(STORES["reprinted"]):
                "python -m specmirror.harness.run_rq1_full --corpus humaneval_plus_reparsed",
            str(STORES["nodoc"]):
                "python -m specmirror.harness.run_rq1_full --corpus humaneval_plus_nodoc"}):
        return
    stores = {k: load(p) for k, p in STORES.items()}
    for k, s in stores.items():
        if s.get("b4") != s["specmirror"]:
            print(f"note: {k}: the execution-only variant differs from SpecMirror")
    res = analyse(stores)
    for key, _, _, label in CONDITIONS:
        print(label)
        for m, _ in METHODS:
            r = res[key][m]
            print(f"  {m:<11} f {r['flags']}/{r['clauses']} = {r['f']:.3f} "
                  f"[{r['f_ci'][0]:.3f},{r['f_ci'][1]:.3f}]  kbar {r['kbar']:.2f}  "
                  f"unit FA {r['alarms']}/{r['units']} = {r['fa']:.3f} "
                  f"[{r['fa_ci'][0]:.2f},{r['fa_ci'][1]:.2f}]  law {r['law']:.3f}")
    a.out.write_text(table_main(res), encoding="utf-8")
    a.out_full.write_text(table_full(res), encoding="utf-8")
    print(f"wrote {a.out} and {a.out_full}")


if __name__ == "__main__":
    main()
