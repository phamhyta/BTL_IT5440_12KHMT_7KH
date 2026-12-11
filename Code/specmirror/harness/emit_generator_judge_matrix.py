"""The generator x judge matrix: the only test of Prop. 4(a).

Asm. 1 / Prop. 4(a) says a judge drawn from the generator's own family accepts more of
THAT generator's violations than a judge from another family does. This is not identified from any one judge's rates -- every measured (eps_J, beta_J) is
consistent with a whole range of pi_phi -- so the identifying comparison is the CONTRAST:
the same violations, judged same-family and cross-family.

Inputs. ``data/corpus/llm_generated/<family>.jsonl`` from ``gen_llm_corpus``: real
generations with an execution verdict against the plus tests.

Clause labels are execution-derived, never judged. Clauses come from lifting the CANONICAL
solution, so they state intended behaviour; each clause's acceptance test is then run
against the generated code:
    violated -- test fails on the generation (and passes on the canonical)
    holds    -- test passes on the generation
    unusable -- the test fails or errors on the CANONICAL, so it decides nothing; dropped
That last case is dropped rather than counted as `holds`, which would silently convert
reconstruction error into judge accuracy.

Rates, per (generator family, judge family, regime), over clauses of that generator's code:
    eps  = P[judge says holds    | clause violated]   acceptance error
    beta = P[judge says violated | clause holds]      false alarm
The contrast is eps on the diagonal minus the mean eps off it, per generator and pooled,
with a paired bootstrap CI.

The restriction this rests on, which the results file must state: the contrast is a lower
bound on pi_phi only if the two judges have equal GENERIC miss rates. If the same-family
judge is simply weaker, a positive contrast would follow without any shared-representation
effect. beta is reported alongside eps for exactly that reason -- a uniformly weaker judge
should show it there too.

  uv run --extra corpus --extra llm --extra dev python -m \
      specmirror.harness.emit_generator_judge_matrix --families deepseek,gpt4omini,llama
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from specmirror.config import build_backbone, build_family
from specmirror.corpus.loaders import clean_code, load_humaneval_plus
from specmirror.harness.run_judge_frontier import _judge
from specmirror.metrics.bootstrap import bootstrap_ci
from specmirror.reconstruction.lift import lift
from specmirror.sandbox.runner import run_pytest
from specmirror.types import AuditUnit
from specmirror.harness._stores import require_stores

CORPUS_DIR = Path("data/corpus/llm_generated")
STORE = Path("data/runs/generator_judge_matrix.jsonl")
OUT = Path("data/runs/tab_genjudge.tex")
JSON_OUT = Path("data/runs/generator_judge_matrix.json")
BOOTSTRAP = 10_000
BOOT_SEED = 20260930


def _rows(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


def _label_clauses(clauses, gen_code: str, canonical: str, timeout_s: int) -> list[tuple]:
    """[(clause, 'violated'|'holds')] -- execution-derived, canonical-validated."""
    out = []
    for c in clauses:
        t = c.payload.get("test_code")
        if not t:
            continue
        on_can = run_pytest(canonical, t, timeout_s=timeout_s)
        if on_can.tests == 0 or on_can.timed_out or not on_can.passed:
            continue  # the test is wrong about the ORIGINAL: it decides nothing
        on_gen = run_pytest(gen_code, t, timeout_s=timeout_s)
        if on_gen.tests == 0 or on_gen.timed_out:
            continue
        out.append((c, "holds" if on_gen.passed else "violated"))
    return out


def collect(families: list[str], regimes: list[str], limit: int, per_family: int,
            max_cases: int, timeout_s: int, k: int) -> None:
    """Judge each generation's clauses with every judge family; checkpoint per row."""
    items = {it["task_id"]: it for it in load_humaneval_plus(limit)}
    recon = build_backbone()  # reconstruction is fixed; only the JUDGE varies
    judges = {f: build_family(f) for f in families}

    done = {(r["generator"], r["judge"], r["regime"], r["task_id"], r["sample"], r["clause_id"])
            for r in _rows(STORE)}
    STORE.parent.mkdir(parents=True, exist_ok=True)

    with STORE.open("a", encoding="utf-8") as fh:
        for gen in families:
            gens = [r for r in _rows(CORPUS_DIR / f"{gen}.jsonl") if r["status"] in ("pass", "fail")]
            fails = [r for r in gens if r["status"] == "fail"][:per_family]
            # a matched number of conforming generations gives the beta side
            passes = [r for r in gens if r["status"] == "pass"][: len(fails)]
            for g in fails + passes:
                item = items.get(g["task_id"])
                if item is None:
                    continue
                canonical = clean_code(item)
                unit = AuditUnit(unit_id=f"{gen}:{g['task_id']}:{g['sample']}",
                                 benchmark="humaneval_plus", code=canonical,
                                 generator_id="canonical")
                try:
                    _implied, clauses = lift(unit, recon)
                except Exception:
                    continue
                labelled = _label_clauses(clauses, g["code"], canonical, timeout_s)
                for c, truth in labelled:
                    for jf in families:
                        for regime in regimes:
                            key = (gen, jf, regime, g["task_id"], g["sample"], c.clause_id)
                            if key in done:
                                continue
                            try:
                                flagged = _judge(judges[jf], g["code"], c.text, regime, k)
                            except Exception:
                                continue
                            fh.write(json.dumps({
                                "generator": gen, "judge": jf, "regime": regime,
                                "task_id": g["task_id"], "sample": g["sample"],
                                "clause_id": c.clause_id, "gen_status": g["status"],
                                "truth": truth, "flagged_violated": bool(flagged),
                                "same_family": gen == jf,
                            }) + "\n")
                            fh.flush()
    total = 0.0
    for f, b in judges.items():
        inner = getattr(b, "inner", b)
        total += getattr(inner, "total_cost", 0.0)
    print(f"judging cost this run: US${total:.4f}")


def _rates(rows: list[dict]) -> dict:
    viol = [r for r in rows if r["truth"] == "violated"]
    hold = [r for r in rows if r["truth"] == "holds"]
    return {
        "eps": sum(1 for r in viol if not r["flagged_violated"]) / len(viol) if viol else math.nan,
        "beta": sum(1 for r in hold if r["flagged_violated"]) / len(hold) if hold else math.nan,
        "n_violated": len(viol), "n_holds": len(hold),
    }


def _pooled_eps_contrast(rr: list[dict], families: list[str]) -> float:
    """Mean over generators of eps(same-family judge) - mean eps(other judges)."""
    by: dict = {}
    for r in rr:
        if r["truth"] == "violated":
            k = (r["generator"], r["judge"])
            n, m = by.get(k, (0, 0))
            by[k] = (n + 1, m + (not r["flagged_violated"]))
    eps = {k: m / n for k, (n, m) in by.items() if n}
    diffs = []
    for gen in families:
        off = [eps[(gen, jf)] for jf in families if jf != gen and (gen, jf) in eps]
        if (gen, gen) in eps and off:
            diffs.append(eps[(gen, gen)] - sum(off) / len(off))
    return sum(diffs) / len(diffs) if diffs else math.nan


def task_bootstrap(rr: list[dict], families: list[str], n: int = 2000, seed: int = 0
                   ) -> tuple[float, float, float]:
    """Pooled eps contrast with a 95% percentile interval from resampling TASKS.

    Clauses of one task, and the solutions of the three generators to one prompt, are
    not independent, so the task is the resampling unit (as PREREGISTRATION.md fixes for
    RQ5). The earlier interval resampled the three per-generator contrasts, which with
    n = 3 is little more than their minimum and maximum.
    """
    import random
    rng = random.Random(seed)
    by_task: dict = {}
    for r in rr:
        by_task.setdefault(r["task_id"], []).append(r)
    tasks = sorted(by_task)
    stats = []
    for _ in range(n):
        draw = [r for t in (rng.choice(tasks) for _ in tasks) for r in by_task[t]]
        v = _pooled_eps_contrast(draw, families)
        if v == v:
            stats.append(v)
    stats.sort()
    lo = stats[int(0.025 * len(stats))]
    hi = stats[min(len(stats) - 1, int(0.975 * len(stats)))]
    return _pooled_eps_contrast(rr, families), lo, hi


def analyse(families: list[str], regimes: list[str]) -> dict:
    rows = _rows(STORE)
    if not rows:
        raise SystemExit(f"no data in {STORE}: run collect first (see --collect)")
    report: dict = {"matrix": {}, "contrast": {}}
    for regime in regimes:
        rr = [r for r in rows if r["regime"] == regime]
        cells = {}
        for gen in families:
            for jf in families:
                cells[f"{gen}|{jf}"] = _rates([r for r in rr if r["generator"] == gen and r["judge"] == jf])
        report["matrix"][regime] = cells

        per_gen, diag_minus_off = {}, []
        for gen in families:
            d = cells[f"{gen}|{gen}"]["eps"]
            off = [cells[f"{gen}|{jf}"]["eps"] for jf in families
                   if jf != gen and cells[f"{gen}|{jf}"]["eps"] == cells[f"{gen}|{jf}"]["eps"]]
            if d == d and off:
                per_gen[gen] = {"eps_same": d, "eps_cross_mean": sum(off) / len(off),
                                "contrast": d - sum(off) / len(off)}
                diag_minus_off.append(d - sum(off) / len(off))
        pooled = None
        if diag_minus_off:
            pt, lo, hi = bootstrap_ci(diag_minus_off, n_resamples=BOOTSTRAP, seed=BOOT_SEED)
            pt_t, lo_t, hi_t = task_bootstrap(rr, families)
            pooled = {"contrast": pt, "ci": [lo, hi], "n_generators": len(diag_minus_off),
                      "ci_task_bootstrap": [lo_t, hi_t],
                      "n_tasks": len({r["task_id"] for r in rr})}
        # the same contrast on beta: a uniformly weaker same-family judge would show here too
        beta_c = []
        for gen in families:
            d = cells[f"{gen}|{gen}"]["beta"]
            off = [cells[f"{gen}|{jf}"]["beta"] for jf in families
                   if jf != gen and cells[f"{gen}|{jf}"]["beta"] == cells[f"{gen}|{jf}"]["beta"]]
            if d == d and off:
                beta_c.append(d - sum(off) / len(off))
        report["contrast"][regime] = {
            "per_generator": per_gen, "pooled_eps": pooled,
            "pooled_beta_contrast": (sum(beta_c) / len(beta_c)) if beta_c else None,
        }
    return report


def _fmt(x) -> str:
    return "--" if x is None or x != x else f"{x:.3f}"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--families", default="deepseek,gpt4omini,llama")
    ap.add_argument("--regimes", default="oneword,explain")
    ap.add_argument("--limit", type=int, default=164)
    ap.add_argument("--per-family", type=int, default=40,
                    help="cap on failing generations judged per generator (cost control)")
    ap.add_argument("--max-cases", type=int, default=40)
    ap.add_argument("--timeout-s", type=int, default=15)
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--collect", action="store_true", help="judge (costs API calls)")
    ap.add_argument("--analyse-only", action="store_true")
    a = ap.parse_args()
    fams = [f.strip() for f in a.families.split(",") if f.strip()]
    regs = [r.strip() for r in a.regimes.split(",") if r.strip()]

    if a.collect and not a.analyse_only:
        collect(fams, regs, a.limit, a.per_family, a.max_cases, a.timeout_s, a.k)

    if not require_stores(STORE, how='python -m specmirror.harness.emit_generator_judge_matrix --collect'):
        return
    rep = analyse(fams, regs)
    for regime, cells in rep["matrix"].items():
        print(f"\n=== regime: {regime} ===")
        print(f"{'generator':12} " + " ".join(f"{('judge ' + j):>22}" for j in fams))
        for gen in fams:
            line = f"{gen:12} "
            for jf in fams:
                c = cells[f"{gen}|{jf}"]
                mark = "*" if gen == jf else " "
                line += f"{mark}eps {_fmt(c['eps'])} beta {_fmt(c['beta'])}  "
            print(line)
        con = rep["contrast"][regime]
        for gen, d in con["per_generator"].items():
            print(f"  {gen:12} eps same-family {d['eps_same']:.3f} vs cross {d['eps_cross_mean']:.3f} "
                  f"-> contrast {d['contrast']:+.3f}")
        if con["pooled_eps"]:
            p = con["pooled_eps"]
            print(f"  POOLED eps contrast {p['contrast']:+.3f} [{p['ci'][0]:+.3f},{p['ci'][1]:+.3f}] "
                  f"over {p['n_generators']} generators; task bootstrap "
                  f"[{p['ci_task_bootstrap'][0]:+.3f},{p['ci_task_bootstrap'][1]:+.3f}] over {p['n_tasks']} tasks")
        if con["pooled_beta_contrast"] is not None:
            print(f"  same contrast on beta: {con['pooled_beta_contrast']:+.3f} "
                  f"(a uniformly weaker same-family judge would show it here too)")

    JSON_OUT.write_text(json.dumps(rep, indent=2), encoding="utf-8")
    print(f"\nwrote {JSON_OUT}")


if __name__ == "__main__":
    main()
