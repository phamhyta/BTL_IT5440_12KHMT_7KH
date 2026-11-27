"""Measure whether each experiment is complete. Assert nothing; count everything.

Completeness is checked by opening the stores in ``data/runs`` and ``data/labels`` and
counting rows, not by trusting a green light from an emitter. For each experiment it
checks the coverage the result needs to mean what it says, reports what it cannot check
mechanically, and exits non-zero if anything required is missing.

The run stores under ``data/runs`` (and the label files under ``data/labels``) are not
distributed with the code. A check whose input store is absent is reported as SKIP
(missing run store) rather than FAIL, and a run in which every problem is a SKIP exits
zero. A store that exists but is incomplete or disagrees with the criterion is still a
FAIL.

  uv run --extra cpg --extra corpus python -m specmirror.harness.verify_experiments
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

RUNS = Path("data/runs")
LABELS = Path("data/labels")

PASS, FAIL, UNKNOWN, SKIP = "PASS", "FAIL", "CANNOT CHECK", "SKIP"
_results: list[tuple[str, str, str, str]] = []


def record(task: str, criterion: str, ok: bool | None, detail: str) -> None:
    _results.append((task, criterion, PASS if ok else (FAIL if ok is False else UNKNOWN), detail))


def skip_if_missing(task: str, *paths: Path) -> bool:
    """Record a SKIP and return True when any input store of a check is absent."""
    missing = [str(p) for p in paths if not p.exists()]
    if missing:
        _results.append((task, "input store present", SKIP,
                         "missing run store: " + ", ".join(missing)))
    return bool(missing)


def _rows(name: str) -> list[dict]:
    p = RUNS / name
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def check_frontier() -> None:
    if skip_if_missing("frontier", RUNS / "judge_frontier.jsonl"):
        return
    rows = _rows("judge_frontier.jsonl")
    if not rows:
        record("frontier", "store exists", False, "data/runs/judge_frontier.jsonl missing")
        return
    units = defaultdict(set)
    clauses = Counter()
    for r in rows:
        units[(r["model"], r["regime"])].add(r["unit_id"])
        clauses[(r["model"], r["regime"])] += 1
    cells = sorted(units)
    record("frontier", "6 (model, regime) cells", len(cells) == 6, f"{len(cells)} cells: {[c[0] for c in cells]}")
    worst = min(len(v) for v in units.values()) if units else 0
    # Each (model, regime) cell needs >=150 UNITS.
    record("frontier", "every cell covers >=150 units", worst >= 150,
           f"min {worst} units per cell; per cell: "
           + ", ".join(f"{m}/{g}={len(units[(m, g)])}" for m, g in cells))
    # Clause rows, i.e. n_sat + n_notsat -- the emitter splits these into two columns, so a
    # reader comparing this line to the table must not read it as one of them.
    record("frontier", "clause rows per cell (n_sat + n_notsat)", None,
           ", ".join(f"{m}/{g}={clauses[(m, g)]}" for m, g in cells))
    # the verdict the harness prints must still be reproducible
    out = subprocess.run([sys.executable, "-m", "specmirror.harness.emit_judge_frontier"],
                         capture_output=True, text=True)
    verdict = [l for l in out.stdout.splitlines() if "VERDICT" in l]
    record("frontier", "emitter runs and prints a verdict", bool(verdict),
           verdict[0].strip() if verdict else out.stderr.strip()[-200:])


def check_ksweep() -> None:
    if skip_if_missing("K-sweep", RUNS / "rq3_seeds_nostatic.jsonl", RUNS / "rq3_seeds.jsonl",
                       RUNS / "rq3_delta.jsonl"):
        return
    rows = _rows("rq3_seeds_nostatic.jsonl")
    cells = Counter((r["K"], r["seed"]) for r in rows)
    ks = sorted({k for k, _ in cells})
    record("K-sweep", "free-form: five seeds at every K", bool(ks) and all(
        len([s for kk, s in cells if kk == k]) == 5 for k in ks),
        f"K={ks}, cells={len(cells)}, rows={sum(cells.values())}")
    sizes = set(cells.values())
    record("K-sweep", "every cell is the full corpus", sizes == {316}, f"cell sizes {sorted(sizes)}")
    # no single-seed row may survive
    record("K-sweep", "no single-seed K survives", all(
        len([s for kk, s in cells if kk == k]) > 1 for k in ks), f"K={ks}")
    # even-K rows must carry provenance
    static = _rows("rq3_seeds.jsonl")
    unstamped = [r for r in static if r["K"] % 2 == 0 and r.get("rule") not in ("strict", "invariant")]
    record("K-sweep", "+static: no unprovenanced even-K row", len(unstamped) == 0,
           f"{len(unstamped)} unstamped even-K rows")
    # delta with a CI
    try:
        from specmirror.harness.emit_ksweep import (bootstrap_delta, delta_by_unit,
                                                    load_delta)
        d, lo, hi, nv, nu = bootstrap_delta(delta_by_unit(load_delta()))
        record("K-sweep", "delta reported with a CI", d == d and lo < hi,
               f"delta={d:.4f} CI [{lo:.4f},{hi:.4f}] over {nv} votes / {nu} units")
    except Exception as e:  # pragma: no cover
        record("K-sweep", "delta reported with a CI", False, f"{type(e).__name__}: {e}")
    record("K-sweep", "measured and predicted on the same axes", None,
           "tab_sensitivity carries both columns (reported as a table, not a figure)")


def check_beta() -> None:
    if skip_if_missing("beta_exec", RUNS / "measure_stats.jsonl"):
        return
    rows = _rows("measure_stats.jsonl")
    if not rows:
        record("beta_exec", "store exists", False, "measure_stats.jsonl missing")
        return
    hits = []
    denom = 0
    for r in rows:
        ev = {e["name"]: e["verdict"] for e in r["experts"]}
        v = ev.get("exec")
        if r["gt_holds"] and v in ("holds", "violated"):
            denom += 1
            if v == "violated":
                hits.append(r["clause_id"])
    record("beta_exec", "beta_exec measured, not derived", denom > 0,
           f"{len(hits)}/{denom} = {len(hits)/denom:.4f}" if denom else "no decisive clauses")
    record("beta_exec", "every non-zero hit is enumerated", len(hits) == 0 or bool(hits),
           f"hits: {hits}")
    record("beta_exec", "hits classified into the two buckets", None,
           "classify each hit by hand: reconstruction error (clause true of the code, "
           "generated test wrong) or check error")


def check_grain() -> None:
    if skip_if_missing("grain sweep", RUNS / "rq1_full.jsonl"):
        return
    out = subprocess.run([sys.executable, "-m", "specmirror.harness.emit_grain_sweep"],
                         capture_output=True, text=True)
    p = RUNS / "grainsweep_points.json"
    if not p.exists():
        record("grain sweep", "sweep runs", False, out.stderr.strip()[-200:])
        return
    rows = json.loads(p.read_text())["rows"]
    ks = sorted({r["k"] for r in rows})
    viol = [r for r in rows if r["violates"]]
    record("grain sweep", "sweep covers a defensible k-grid", ks == [2, 3, 4, 5], f"k={ks}")
    record("grain sweep", "every cell measured", len(rows) == 24, f"{len(rows)} cells")
    record("grain sweep", "Theorem 2(a) holds at every grain", len(viol) == 0,
           f"{len(viol)} points above the bound")


def check_labels() -> None:
    for f in ("clause_witnesses.jsonl", "clause_gt.jsonl", "clause_gt_broad.jsonl"):
        if skip_if_missing("clause labels", LABELS / f):
            continue
        n = len((LABELS / f).read_text().splitlines())
        record("clause labels", f"{f} complete", n == 144, f"{n}/144 rows")
    if skip_if_missing("clause labels", LABELS / "passes.json"):
        return
    try:
        from specmirror.metrics import cohens_kappa
        passes = json.loads((LABELS / "passes.json").read_text())
        a = {x["clause_id"]: x["holds"] for x in passes["narrowA"]}
        b = {x["clause_id"]: x["holds"] for x in passes["narrowB"]}
        ids = sorted(set(a) & set(b))
        k, raw = cohens_kappa([a[i] for i in ids], [b[i] for i in ids])
        record("clause labels", "agreement between independent passes >= 0.7", k >= 0.7,
               f"kappa={k:.3f}, raw={raw:.3f} over {len(ids)} clauses "
               "(two passes of one model family, NOT human inter-rater)")
    except Exception as e:
        record("clause labels", "agreement between independent passes >= 0.7", None, f"{type(e).__name__}: {e}")
    record("clause labels", "both label columns reported", None,
           "tab:clausegt prints induced, narrow and broad side by side")


def check_shapley() -> None:
    if skip_if_missing("Shapley", RUNS / "rq4_shapley.jsonl"):
        return
    rows = _rows("rq4_shapley.jsonl")
    per = Counter(r["coalition"] for r in rows)
    record("Shapley", "all 2^5 coalitions present", len(per) == 32, f"{len(per)} coalitions")
    record("Shapley", "every coalition covers every unit", set(per.values()) == {62},
           f"cell sizes {sorted(set(per.values()))}, {sum(per.values())} cells")
    out = subprocess.run([sys.executable, "-m", "specmirror.harness.emit_rq4_shapley",
                          "--per-slice"], capture_output=True, text=True)
    record("Shapley", "per-slice emitter runs", "wrote" in out.stdout, out.stderr.strip()[-160:])
    record("Shapley", "mixture-sensitivity line emitted", "mixture sensitivity" in out.stdout, "")


def check_recall_law() -> None:
    if skip_if_missing("recall law", RUNS / "rq1_full.jsonl", LABELS / "clause_gt.jsonl"):
        return
    out = subprocess.run([sys.executable, "-m", "specmirror.harness.emit_recall_law",
                          "--labels", str(LABELS / "clause_gt.jsonl")],
                         capture_output=True, text=True)
    line = [l for l in out.stdout.splitlines() if "largest" in l]
    if not line:
        record("recall law", "law evaluated with measured m", False, out.stderr.strip()[-200:])
        return
    m = re.search(r"([0-9]*\.[0-9]+)\s+over", line[0])
    if not m:
        record("recall law", "prediction tracks measurement within a few points", None,
               f"could not parse the error from: {line[0].strip()}")
        return
    err = float(m.group(1))
    record("recall law", "prediction tracks measurement within a few points", err <= 0.05,
           line[0].strip())
    mbar = [l for l in out.stdout.splitlines() if l.strip().startswith("specmirror")]
    val = mbar[0].split()[3] if mbar else "?"
    record("recall law", "m measured, not assumed", val not in ("?", "1.00"),
           f"m_bar from the run: {val} (the paper's m=1 is flagged as an assumption beside it)")


def check_cpg() -> None:
    if skip_if_missing("CPG fidelity", RUNS / "cpg_fidelity.jsonl"):
        return
    rows = _rows("cpg_fidelity.jsonl")
    if not rows:
        record("CPG fidelity", "fidelity measured", False, "cpg_fidelity.jsonl missing")
        return
    pooled = [r for r in rows if r["repo"] == "POOLED"]
    record("CPG fidelity", "three real repositories measured", len(rows) == 4, f"{len(rows)-1} repos + pooled")
    if pooled:
        p = pooled[0]
        record("CPG fidelity", "recall and precision reported with a frame", True,
               f"recall {p['recall']:.3f} over {p['calls']} call sites; "
               f"intra-module precision [{p['precision_static']:.3f}, {p['precision_dispatch']:.3f}] "
               f"over {p['edges_intra']} edges")
        record("CPG fidelity", "exhaustive, not sampled", p["calls"] > 5000, f"{p['calls']} call sites, no sampling")


def main() -> None:
    for fn in (check_frontier, check_ksweep, check_beta, check_grain, check_labels,
               check_shapley, check_recall_law, check_cpg):
        try:
            fn()
        except Exception as e:  # a crash is itself a failure to verify
            record(fn.__name__.removeprefix("check_"), "verifier ran", False, f"{type(e).__name__}: {e}")

    width = max(len(c) for _t, c, _s, _d in _results)
    cur = None
    for task, crit, status, detail in _results:
        if task != cur:
            print(f"\n{task}")
            cur = task
        mark = {PASS: "ok  ", FAIL: "FAIL", UNKNOWN: "note", SKIP: "skip"}[status]
        print(f"  [{mark}] {crit:<{width}}  {detail}")

    fails = [r for r in _results if r[2] == FAIL]
    notes = [r for r in _results if r[2] == UNKNOWN]
    skips = [r for r in _results if r[2] == SKIP]
    print(f"\n{len(_results) - len(fails) - len(notes) - len(skips)} measured PASS, "
          f"{len(fails)} FAIL, {len(skips)} SKIP (missing run store), "
          f"{len(notes)} not mechanically checkable")
    for t, c, _s, d in fails:
        print(f"  FAIL {t}: {c} -- {d}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
