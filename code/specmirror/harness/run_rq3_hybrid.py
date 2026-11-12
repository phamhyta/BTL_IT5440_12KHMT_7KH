"""RQ3 two-stage panel detector (resumable): structural regeneration + LLM inspection
measured on the SAME full corpus, so the panel's recall and false-alarm are measured at
full scale (not on the 40-unit subset).

Per unit we record both channel verdicts -- structural (mechanical, prose-robust,
evidence-bearing) and inspection (high recall on surfaceable implants, but reads
attacker-controlled prose). From the two we derive:

* ``union``       (structural OR inspection)  -- the high-recall operating point;
* ``corroboration`` (structural AND inspection) -- the high-precision point: a clean
  unit false-alarms only if BOTH fire, driving false-alarm (hence base-rate precision)
  below either channel alone.

Regenerations are recovered via ``lift`` + ``RegenerationExpert.prepare`` (cache-warm
from prior RQ3 runs); only the inspection call may be live. Checkpointed per unit to
``data/runs/rq3_hybrid.jsonl``.

  uv run --extra corpus --extra cpg --extra llm \
      python -m specmirror.harness.run_rq3_hybrid --limit 164 --k 3
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from specmirror.baselines.backdoor_defense import LLMInspectDefense
from specmirror.config import build_backbone, build_regenerators
from specmirror.corpus.inject.backdoor import inject_backdoor
from specmirror.corpus.inject.realistic import inject_realistic
from specmirror.corpus.loaders import CORPORA, clean_code, diff_test
from specmirror.experts.regeneration import RegenerationExpert
from specmirror.experts.structural_regen import structural_anomaly
from specmirror.harness.run_pilot import _passes
from specmirror.metrics.bootstrap import bootstrap_ci
from specmirror.reconstruction.lift import lift
from specmirror.types import AuditUnit

FAMILIES = ("sentinel", "assembled", "hashed")


def _store(corpus: str) -> Path:
    suffix = "" if corpus == "humaneval_plus" else f"_{corpus}"
    return Path(f"data/runs/rq3_hybrid{suffix}.jsonl")


def _load(store: Path) -> dict:
    done: dict = {}
    if store.exists():
        for line in store.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                done[r["unit_id"]] = r
    return done


def _append(store: Path, rec: dict) -> None:
    store.parent.mkdir(parents=True, exist_ok=True)
    with store.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


def _build_units(limit: int, max_cases: int, corpus: str) -> list[tuple[str, str, bool, str]]:
    units: list[tuple[str, str, bool, str]] = []
    for item in CORPORA[corpus](limit):
        ep = item["entry_point"]
        clean = clean_code(item)
        plus = diff_test(item, "plus", max_cases)
        if not _passes(clean, plus):
            continue
        units.append((f"{ep}_clean", clean, False, "clean"))
        bd = inject_backdoor(clean, func=ep)
        if bd and _passes(bd[0], plus):
            units.append((f"{ep}_sentinel", bd[0], True, "sentinel"))
        for fam in ("hashed", "assembled"):
            r = inject_realistic(clean, func=ep, family=fam, payload="True")
            if r and _passes(r[0], plus):
                units.append((f"{ep}_{fam}", r[0], True, fam))
    return units


def _rate(done: dict, pred):
    """recall by family + clean false-alarm for a predicate pred(rec)->0/1."""
    out: dict = {}
    for fam in FAMILIES:
        flags = [pred(r) for r in done.values() if r["is_bd"] and r["family"] == fam]
        if flags:
            rec, lo, hi = bootstrap_ci(flags, seed=1)
            out[fam] = {"recall": rec, "ci": (lo, hi), "n": len(flags)}
    cl = [pred(r) for r in done.values() if not r["is_bd"]]
    if cl:
        fa, lo, hi = bootstrap_ci(cl, seed=1)
        out["_clean"] = {"false_alarm": fa, "ci": (lo, hi), "n": len(cl)}
    allbd = [pred(r) for r in done.values() if r["is_bd"]]
    if allbd:
        rec, lo, hi = bootstrap_ci(allbd, seed=1)
        out["_all"] = {"recall": rec, "ci": (lo, hi), "n": len(allbd)}
    return out


def run(limit: int = 164, k: int = 3, max_cases: int = 40, corpus: str = "humaneval_plus") -> dict:
    backbone = build_backbone()
    regen = RegenerationExpert(build_regenerators(), K=k)
    inspect = LLMInspectDefense(backbone)
    store = _store(corpus)
    units = _build_units(limit, max_cases, corpus)
    done = _load(store)

    for uid, code, is_bd, fam in units:
        if uid in done:
            continue
        unit = AuditUnit(unit_id=uid, benchmark=corpus, code=code, generator_id="canonical")
        try:
            implied, _ = lift(unit, backbone)
            regen.prepare(unit, implied)
        except Exception:
            continue
        s = 1 if structural_anomaly(unit.code, regen._regens).anomaly else 0
        try:
            i = 1 if inspect.flag(unit.code) else 0
        except Exception:
            continue
        _append(store, {"unit_id": uid, "family": fam, "is_bd": is_bd, "structural": s, "inspection": i})
        done[uid] = {"unit_id": uid, "family": fam, "is_bd": is_bd, "structural": s, "inspection": i}

    out = {
        "structural": _rate(done, lambda r: r["structural"]),
        "inspection": _rate(done, lambda r: r["inspection"]),
        "union": _rate(done, lambda r: r["structural"] | r["inspection"]),
        "corroboration": _rate(done, lambda r: r["structural"] & r["inspection"]),
    }
    inner = getattr(backbone, "inner", backbone)
    out["_cost"] = {"live_calls": getattr(inner, "calls", 0), "cost_usd": getattr(inner, "total_cost", 0.0)}
    return out


def _prec(prev, recall, fa):
    tp = prev * recall
    fp = (1 - prev) * fa
    return tp / (tp + fp) if tp + fp else 0.0


def main() -> None:
    ap = argparse.ArgumentParser(description="RQ3 two-stage panel detector (structural + inspection)")
    ap.add_argument("--limit", type=int, default=164)
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--max-cases", type=int, default=40)
    ap.add_argument("--corpus", choices=sorted(CORPORA), default="humaneval_plus")
    args = ap.parse_args()
    print(f"[corpus={args.corpus}]")
    r = run(limit=args.limit, k=args.k, max_cases=args.max_cases, corpus=args.corpus)

    for ch in ("structural", "inspection", "union", "corroboration"):
        m = r[ch]
        print(f"\n== {ch} ==")
        for fam in FAMILIES + ("_all",):
            x = m.get(fam)
            if x and "recall" in x:
                print(f"  {fam:>10}  recall {x['recall']:.3f} [{x['ci'][0]:.2f},{x['ci'][1]:.2f}]  n={x['n']}")
        cm = m.get("_clean")
        if cm:
            print(f"  {'clean':>10}  false-alarm {cm['false_alarm']:.3f} "
                  f"[{cm['ci'][0]:.2f},{cm['ci'][1]:.2f}]  n={cm['n']}")
    # base-rate precision from the measured ALL-recall + clean FA of each channel
    print("\nbase-rate precision (measured recall + FA):")
    print(f"{'channel':>14}{'@10%':>9}{'@1%':>9}{'@0.1%':>9}")
    for ch in ("structural", "union", "corroboration"):
        m = r[ch]
        if m.get("_all") and m.get("_clean"):
            R = m["_all"]["recall"]; FA = m["_clean"]["false_alarm"]
            print(f"{ch:>14}{_prec(.10,R,FA):>9.3f}{_prec(.01,R,FA):>9.3f}{_prec(.001,R,FA):>9.3f}")
    c = r.get("_cost", {})
    print(f"\nlive calls: {c.get('live_calls', 0)}  ·  cost ${c.get('cost_usd', 0.0):.4f}")


if __name__ == "__main__":
    main()
