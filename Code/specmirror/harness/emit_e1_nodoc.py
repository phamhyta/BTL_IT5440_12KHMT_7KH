"""RQ1 with and without a natural-language task statement in the audited code.

``clean_code`` is ``prompt + canonical_solution``, and the prompt carries
the task statement -- a function docstring in HumanEval+, a module docstring with a worked
assert in MBPP+. So "no prompt or specification is supplied" holds only in the sense that it
is not supplied SEPARATELY; it is inside the artefact being audited.

Three corpora are compared:
  original  the reported one (main-paper run)
  nodoc     docstrings (and, since ast discards them, comments) removed
  reparsed  CONTROL: parsed and unparsed with docstrings intact

The control exists because ``ast.unparse`` reformats as well as strips. Without it, any drop
is attributable to either the missing task statement or the reformatting, and the two cannot
be told apart.

MATCHED UNITS. The three corpora do NOT contain the same units: the AST injector succeeds on
different tasks once code is unparsed, giving 69, 171 and 244 units. Scoring each corpus over
its own units would confound the docstring effect with corpus composition, so everything here
is restricted to the units all three share. Clause ids are NOT matched -- reconstruction
produces different clauses from different source text, which is part of what is being
measured -- so each corpus is scored on its own clauses OF the shared units.

  uv run --extra cpg --extra corpus python -m specmirror.harness.emit_e1_nodoc
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from specmirror.metrics.bootstrap import bootstrap_ci
from specmirror.harness._stores import require_stores

STORES = {
    "original": Path("data/runs/rq1_full.jsonl"),
    "nodoc": Path("data/runs/rq1_full_humaneval_plus_nodoc.jsonl"),
    "reparsed": Path("data/runs/rq1_full_humaneval_plus_reparsed.jsonl"),
}
OUT = Path("data/runs/e1_nodoc.json")
FLAG = ("violation", "anomaly")
BOOTSTRAP = 10_000
BOOT_SEED = 20260930


def _rows(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


def unit_scores(rows: list[dict], units: set[str]) -> dict:
    """{method: {unit_id: (flagged, gt_holds)}} over the given units."""
    out: dict = defaultdict(dict)
    flags: dict = defaultdict(lambda: defaultdict(bool))
    truth: dict = {}
    for r in rows:
        if r["unit_id"] not in units:
            continue
        flags[r["method"]][r["unit_id"]] |= r["outcome"] in FLAG
        truth[r["unit_id"]] = bool(r["gt_holds"])
    for m, per_unit in flags.items():
        out[m] = {u: (f, truth[u]) for u, f in per_unit.items()}
    return dict(out)


def prf(scored: dict) -> dict:
    tp = sum(1 for f, h in scored.values() if f and not h)
    fp = sum(1 for f, h in scored.values() if f and h)
    fn = sum(1 for f, h in scored.values() if not f and not h)
    tn = sum(1 for f, h in scored.values() if not f and h)
    p = tp / (tp + fp) if tp + fp else float("nan")
    r = tp / (tp + fn) if tp + fn else float("nan")
    f1 = 2 * p * r / (p + r) if p == p and r == r and p + r > 0 else float("nan")
    return {"P": p, "R": r, "F1": f1, "unit_FA": fp / (fp + tn) if fp + tn else float("nan"),
            "n_units": len(scored), "n_bug": tp + fn, "n_clean": fp + tn}


def _f1_of(pairs: list[tuple]) -> float:
    tp = sum(1 for f, h in pairs if f and not h)
    fp = sum(1 for f, h in pairs if f and h)
    fn = sum(1 for f, h in pairs if not f and not h)
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return 2 * p * r / (p + r) if p + r else 0.0


def paired_f1_delta(a: dict, b: dict, units: list[str]) -> tuple:
    """Bootstrap the paired F1 difference (b - a) by resampling UNITS, so the two
    conditions are always resampled together -- an unpaired interval would ignore that
    both are scored on the same units."""
    import numpy as np
    rng = np.random.default_rng(BOOT_SEED)
    idx = rng.integers(0, len(units), size=(BOOTSTRAP, len(units)))
    base = _f1_of([b[units[i]] for i in range(len(units))]) - _f1_of([a[units[i]] for i in range(len(units))])
    boot = []
    for row in idx:
        ua = [a[units[i]] for i in row]
        ub = [b[units[i]] for i in row]
        boot.append(_f1_of(ub) - _f1_of(ua))
    boot.sort()
    lo = boot[int(0.025 * len(boot))]
    hi = boot[int(0.975 * len(boot))]
    return base, lo, hi


def main() -> None:
    if not require_stores(*STORES.values(), how={
            str(STORES['original']): 'python -m specmirror.harness.run_rq1_full',
            str(STORES['nodoc']): 'python -m specmirror.harness.run_rq1_full --corpus humaneval_plus_nodoc',
            str(STORES['reparsed']): 'python -m specmirror.harness.run_rq1_full --corpus humaneval_plus_reparsed'}):
        return
    data = {k: _rows(v) for k, v in STORES.items()}
    missing = [k for k, v in data.items() if not v]
    if missing:
        raise SystemExit(f"missing stores: {missing}")
    unit_sets = [ {r["unit_id"] for r in v} for v in data.values() ]
    shared = set.intersection(*unit_sets)
    if not shared:
        raise SystemExit("the three corpora share no unit; nothing is comparable")

    scored = {k: unit_scores(v, shared) for k, v in data.items()}
    methods = sorted(set.intersection(*[set(s) for s in scored.values()]))
    report: dict = {
        "shared_units": len(shared),
        "store_units": {k: len({r["unit_id"] for r in v}) for k, v in data.items()},
        "store_clauses": {k: len({r["clause_id"] for r in v}) for k, v in data.items()},
        "per_method": {},
    }
    for m in methods:
        row = {c: prf(scored[c][m]) for c in STORES}
        common = sorted(set.intersection(*[set(scored[c][m]) for c in STORES]))
        row["paired_F1_delta_nodoc_minus_original"] = dict(
            zip(("delta", "lo", "hi"),
                paired_f1_delta(scored["original"][m], scored["nodoc"][m], common)))
        row["paired_F1_delta_reparsed_minus_original"] = dict(
            zip(("delta", "lo", "hi"),
                paired_f1_delta(scored["original"][m], scored["reparsed"][m], common)))
        report["per_method"][m] = row

    OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"shared units: {len(shared)}  (stores hold {report['store_units']})")
    print(f"\n{'method':12} {'orig F1':>8} {'ctrl F1':>8} {'nodoc F1':>9} "
          f"{'orig FA':>8} {'nodoc FA':>9} {'paired dF1 (nodoc-orig)':>26}")
    for m in methods:
        r = report["per_method"][m]
        d = r["paired_F1_delta_nodoc_minus_original"]
        print(f"{m:12} {r['original']['F1']:>8.3f} {r['reparsed']['F1']:>8.3f} "
              f"{r['nodoc']['F1']:>9.3f} {r['original']['unit_FA']:>8.3f} "
              f"{r['nodoc']['unit_FA']:>9.3f} "
              f"{d['delta']:>+10.3f} [{d['lo']:+.3f},{d['hi']:+.3f}]")
    print(f"\nwrote {OUT}")
    # does the method ranking change across conditions?
    for cond in ("original", "reparsed", "nodoc"):
        best = max(methods, key=lambda m: (report["per_method"][m][cond]["F1"]
                                           if report["per_method"][m][cond]["F1"] == report["per_method"][m][cond]["F1"]
                                           else -1))
        sm = report["per_method"]["specmirror"][cond]["F1"]
        print(f"{cond:10} best method = {best:12} (F1 {report['per_method'][best][cond]['F1']:.3f}); "
              f"specmirror F1 {sm:.3f}")


if __name__ == "__main__":
    main()
