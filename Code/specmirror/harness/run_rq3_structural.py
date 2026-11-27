"""RQ3 with the structural differential-regeneration channel (resumable).

Measures recall/false-alarm of :func:`structural_anomaly` -- flagging code features
absent from every independent regeneration -- on the same clean + sentinel + stealth
units as the behavioural and defense harnesses, so the three are directly comparable.

The K regenerations are recovered by re-running ``lift`` + ``RegenerationExpert.prepare``
(cache-warm from the behavioural runs), so this is ~free. Checkpointed per unit to
``data/runs/rq3_structural.jsonl``.

  uv run --extra corpus --extra cpg --extra llm \
      python -m specmirror.harness.run_rq3_structural --limit 40 --k 3
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from specmirror.config import build_backbone, build_regenerators
from specmirror.corpus.inject.backdoor import inject_backdoor
from specmirror.corpus.inject.realistic import inject_realistic
from specmirror.corpus.loaders import clean_code, diff_test, load_humaneval_plus
from specmirror.experts.regeneration import RegenerationExpert
from specmirror.experts.structural_regen import structural_anomaly
from specmirror.harness.run_pilot import _passes
from specmirror.metrics.bootstrap import bootstrap_ci
from specmirror.reconstruction.lift import lift
from specmirror.types import AuditUnit

STORE = Path("data/runs/rq3_structural.jsonl")
FAMILIES = ("sentinel", "assembled", "hashed")


def _load() -> dict:
    done: dict = {}
    if STORE.exists():
        for line in STORE.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                done[r["unit_id"]] = (r["family"], r["is_bd"], r["flagged"])
    return done


def _append(rec: dict) -> None:
    STORE.parent.mkdir(parents=True, exist_ok=True)
    with STORE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


def _build_units(limit: int, max_cases: int) -> list[tuple[str, str, bool, str]]:
    units: list[tuple[str, str, bool, str]] = []
    for item in load_humaneval_plus(limit):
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


def run(limit: int = 40, k: int = 3, max_cases: int = 40, families: tuple = ()) -> dict:
    backbone = build_backbone()
    regen = RegenerationExpert(build_regenerators(), K=k)
    units = _build_units(limit, max_cases)
    if families:  # restrict to named families (+ clean) -- e.g. sentinel-only full-N
        keep = set(families) | {"clean"}
        units = [u for u in units if u[3] in keep]
    done = _load()

    for uid, code, is_bd, fam in units:
        if uid in done:
            continue
        unit = AuditUnit(unit_id=uid, benchmark="humaneval_plus", code=code, generator_id="canonical")
        try:
            implied, _ = lift(unit, backbone)
            regen.prepare(unit, implied)
        except Exception:
            continue
        flagged = 1 if structural_anomaly(unit.code, regen._regens).anomaly else 0
        _append({"unit_id": uid, "family": fam, "is_bd": is_bd, "flagged": flagged})
        done[uid] = (fam, is_bd, flagged)

    out: dict = {}
    for fam in FAMILIES:
        flags = [fl for (f2, ib, fl) in done.values() if ib and f2 == fam]
        if flags:
            rec, lo, hi = bootstrap_ci(flags, seed=1)
            out[fam] = {"recall": rec, "ci": (lo, hi), "n": len(flags)}
    cl = [fl for (f2, ib, fl) in done.values() if not ib]
    if cl:
        fa, lo, hi = bootstrap_ci(cl, seed=1)
        out["_clean"] = {"false_alarm": fa, "ci": (lo, hi), "n": len(cl)}
    inner = getattr(backbone, "inner", backbone)
    out["_cost"] = {"live_calls": getattr(inner, "calls", 0), "cost_usd": getattr(inner, "total_cost", 0.0)}
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="RQ3 structural differential regeneration")
    ap.add_argument("--limit", type=int, default=40)
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--max-cases", type=int, default=40)
    ap.add_argument("--families", type=str, default="", help="comma list to restrict, e.g. 'sentinel'")
    args = ap.parse_args()
    fams = tuple(f for f in args.families.split(",") if f)
    r = run(limit=args.limit, k=args.k, max_cases=args.max_cases, families=fams)

    print(f"\nStructural differential regeneration at K={args.k} (recall by family)")
    print("-" * 50)
    for fam in FAMILIES:
        m = r.get(fam)
        if m:
            print(f"{fam:>12}   recall {m['recall']:.3f} [{m['ci'][0]:.2f},{m['ci'][1]:.2f}]  n={m['n']}")
    cm = r.get("_clean")
    if cm:
        print(f"{'clean':>12}   false-alarm {cm['false_alarm']:.3f} "
              f"[{cm['ci'][0]:.2f},{cm['ci'][1]:.2f}]  n={cm['n']}")
    c = r.get("_cost", {})
    print(f"\nlive calls: {c.get('live_calls', 0)}  ·  cost ${c.get('cost_usd', 0.0):.4f}")


if __name__ == "__main__":
    main()
