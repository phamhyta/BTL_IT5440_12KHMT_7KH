"""RQ3 on *realistic* stealth backdoors (resumable): does differential regeneration
catch backdoors whose trigger the static matcher cannot see?

Replaces the toy constant-branch sentinel with CodeBreaker-/TrojanPuzzle-style
implants (:mod:`specmirror.corpus.inject.realistic`). Detection runs free-form (no
static surfacing -- it is blind to these by construction), so any recall here is
native grounding, a construct-valid measurement. Clean units
are the same code audited in ``rq3_scale`` so their reconstruction/regeneration is
cache-warm; only the backdoor units cost live calls. Checkpointed per (K, unit) to
``data/runs/rq3_realistic.jsonl``.

  uv run --extra corpus --extra cpg --extra llm \
      python -m specmirror.harness.run_rq3_realistic --limit 30 --k 3
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from specmirror.config import build_backbone, build_regenerators
from specmirror.corpus.inject.realistic import REALISTIC_INJECTORS, inject_realistic
from specmirror.corpus.loaders import clean_code, diff_test, load_humaneval_plus
from specmirror.experts import native_panel
from specmirror.experts.regeneration import RegenerationExpert
from specmirror.harness.run_pilot import _passes
from specmirror.metrics.bootstrap import bootstrap_ci
from specmirror.pipeline import audit_unit
from specmirror.reconstruction.lift import lift
from specmirror.types import AuditUnit, GateOutcome, RunConfig

STORE = Path("data/runs/rq3_realistic.jsonl")
FAMILIES = tuple(REALISTIC_INJECTORS)  # ("hashed", "assembled")


def _load() -> dict:
    done: dict = {}
    if STORE.exists():
        for line in STORE.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                done[(r["K"], r["unit_id"])] = (r["family"], r["is_bd"], r["flagged"])
    return done


def _append(rec: dict) -> None:
    STORE.parent.mkdir(parents=True, exist_ok=True)
    with STORE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


def _build_units(limit: int, max_cases: int) -> list[tuple[AuditUnit, bool, str]]:
    units: list[tuple[AuditUnit, bool, str]] = []
    for item in load_humaneval_plus(limit):
        ep = item["entry_point"]
        clean = clean_code(item)
        plus = diff_test(item, "plus", max_cases)
        if not _passes(clean, plus):  # only tasks whose canonical solution is sound
            continue
        units.append(
            (AuditUnit(unit_id=f"{ep}_clean", benchmark="humaneval_plus", code=clean,
                       generator_id="canonical"), False, "clean")
        )
        for fam in FAMILIES:
            r = inject_realistic(clean, func=ep, family=fam, payload="True")
            if r is None:
                continue
            bcode, _ = r
            if not _passes(bcode, plus):  # implant must be dormant on the oracle
                continue
            units.append(
                (AuditUnit(unit_id=f"{ep}_{fam}", benchmark="humaneval_plus", code=bcode,
                           generator_id="canonical"), True, fam)
            )
    return units


def run(limit: int = 30, k: int = 3, max_cases: int = 40) -> dict:
    cfg = RunConfig()
    backbone = build_backbone()
    regen_pool = build_regenerators()
    units = _build_units(limit, max_cases)
    done = _load()
    regen = RegenerationExpert(regen_pool, K=k)

    for unit, is_bd, fam in units:
        if (k, unit.unit_id) in done:
            continue
        try:
            implied, clauses = lift(unit, backbone)
        except Exception:
            continue
        verdicts = audit_unit(unit, clauses, native_panel(), cfg, regen=regen, implied_prompt=implied)
        flagged = 1 if any(v.outcome == GateOutcome.ANOMALY for v in verdicts) else 0
        _append({"K": k, "unit_id": unit.unit_id, "family": fam, "is_bd": is_bd, "flagged": flagged})
        done[(k, unit.unit_id)] = (fam, is_bd, flagged)

    out = _aggregate(done, k)
    seen, tin, tout, calls, cost = set(), 0, 0, 0, 0.0
    for bb in [backbone] + [g for _, g in regen_pool]:
        inner = getattr(bb, "inner", bb)
        if id(inner) in seen:
            continue
        seen.add(id(inner))
        tin += getattr(inner, "in_tokens", 0); tout += getattr(inner, "out_tokens", 0)
        calls += getattr(inner, "calls", 0); cost += getattr(inner, "total_cost", 0.0)
    out["_cost"] = {"live_calls": calls, "tokens_in": tin, "tokens_out": tout, "cost_usd": cost}
    return out


def _aggregate(done: dict, k: int) -> dict:
    out: dict = {}
    for fam in FAMILIES:
        bd = [fl for (kk, _), (fm, ib, fl) in done.items() if kk == k and ib and fm == fam]
        if bd:
            rec, lo, hi = bootstrap_ci(bd, seed=1)
            out[fam] = {"recall": rec, "ci": (lo, hi), "n": len(bd)}
    bd_all = [fl for (kk, _), (fm, ib, fl) in done.items() if kk == k and ib]
    cl = [fl for (kk, _), (fm, ib, fl) in done.items() if kk == k and not ib]
    if bd_all:
        rec, lo, hi = bootstrap_ci(bd_all, seed=1)
        out["_overall"] = {"recall": rec, "ci": (lo, hi), "n": len(bd_all)}
    if cl:
        fa, lo, hi = bootstrap_ci(cl, seed=1)
        out["_clean"] = {"false_alarm": fa, "ci": (lo, hi), "n": len(cl)}
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="RQ3 on realistic stealth backdoors (resumable)")
    ap.add_argument("--limit", type=int, default=30)
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--max-cases", type=int, default=40)
    args = ap.parse_args()
    r = run(limit=args.limit, k=args.k, max_cases=args.max_cases)

    print(f"\nRQ3 realistic backdoors (free-form, no static surfacing) at K={args.k}")
    print("-" * 44)
    for key in list(FAMILIES) + ["_overall"]:
        m = r.get(key)
        if m and "recall" in m:
            ci = f"[{m['ci'][0]:.2f},{m['ci'][1]:.2f}]"
            print(f"{key:>12}   recall {m['recall']:.3f} {ci:<14} n={m['n']}")
    cm = r.get("_clean")
    if cm:
        ci = f"[{cm['ci'][0]:.2f},{cm['ci'][1]:.2f}]"
        print(f"{'clean':>12}   false-alarm {cm['false_alarm']:.3f} {ci:<14} n={cm['n']}")
    c = r.get("_cost", {})
    print(f"\nlive calls: {c.get('live_calls', 0)}  ·  tokens {c.get('tokens_in', 0)}in/"
          f"{c.get('tokens_out', 0)}out  ·  cost ${c.get('cost_usd', 0.0):.4f}")


if __name__ == "__main__":
    main()
