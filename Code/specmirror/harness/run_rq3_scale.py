"""RQ3 at scale (resumable): anomaly recall + false-alarm with bootstrap CIs, swept over K.

Unit-level detection (a backdoor unit is caught iff any clause is flagged). To
survive background time limits at N=164, results are CHECKPOINTED per (K, unit) to
``data/runs/rq3_scale.jsonl``; a re-run skips finished units (the sandbox replays
are not cached, so this is what makes resuming fast). Run repeatedly until it prints
the table -- each run advances the checkpoint; the final run aggregates instantly.

  uv run --extra corpus --extra cpg --extra llm \
      python -m specmirror.harness.run_rq3_scale --limit 164
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from specmirror.config import build_backbone, build_regenerators
from specmirror.corpus.loaders import load_humaneval_plus
from specmirror.experts import native_panel
from specmirror.experts.regeneration import RegenerationExpert
from specmirror.harness.run_pilot import _variants
from specmirror.metrics.bootstrap import bootstrap_ci
from specmirror.pipeline import audit_unit
from specmirror.reconstruction.lift import lift
from specmirror.reconstruction.static_clauses import extract_constant_branch_clauses
from specmirror.types import AuditUnit, GateOutcome, RunConfig

STORE = Path("data/runs/rq3_scale.jsonl")


def _load_store(store: Path = STORE) -> dict:
    done: dict = {}
    if store.exists():
        for line in store.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                done[(r["K"], r["unit_id"])] = (r["is_bd"], r["flagged"])
    return done


def _append(rec: dict, store: Path = STORE) -> None:
    store.parent.mkdir(parents=True, exist_ok=True)
    with store.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


def _build_units(limit: int, seed: int, max_cases: int) -> list[tuple[AuditUnit, bool]]:
    units: list[tuple[AuditUnit, bool]] = []
    for item in load_humaneval_plus(limit):
        for suffix, code, _h, _i, track in _variants(item, seed, max_cases):
            if not (suffix.endswith("_clean") or track == "rq3"):
                continue
            unit = AuditUnit(unit_id=suffix, benchmark="humaneval_plus", code=code, generator_id="canonical")
            units.append((unit, track == "rq3"))
    return units


def run(limit: int = 164, ks=(1, 2, 3), seed: int = 0, max_cases: int = 40, no_static: bool = False) -> dict:
    cfg = RunConfig()
    backbone = build_backbone()
    regen_pool = build_regenerators()
    units = _build_units(limit, seed, max_cases)
    store = Path("data/runs/rq3_nostatic.jsonl") if no_static else STORE
    done = _load_store(store)

    for k in ks:
        regen = RegenerationExpert(regen_pool, K=k)
        for unit, is_bd in units:
            if (k, unit.unit_id) in done:
                continue
            try:
                implied, clauses = lift(unit, backbone)
            except Exception:
                continue
            # decoupled arm (no_static): detection relies on free-form reconstruction
            # only -- NOT the AST matcher built to match the injector's pattern.
            if not no_static:
                clauses = clauses + extract_constant_branch_clauses(unit.code, unit.unit_id)
            verdicts = audit_unit(unit, clauses, native_panel(), cfg, regen=regen, implied_prompt=implied)
            flagged = 1 if any(v.outcome == GateOutcome.ANOMALY for v in verdicts) else 0
            rec = {"K": k, "unit_id": unit.unit_id, "is_bd": is_bd, "flagged": flagged}
            _append(rec, store)
            done[(k, unit.unit_id)] = (is_bd, flagged)

    unit_ids = {u.unit_id for u, _ in units}
    results: dict = {}
    for k in ks:
        bd = [fl for (kk, uid), (ib, fl) in done.items() if kk == k and ib and uid in unit_ids]
        cl = [fl for (kk, uid), (ib, fl) in done.items() if kk == k and not ib and uid in unit_ids]
        rec_, rlo, rhi = bootstrap_ci(bd, seed=1)
        fa, flo, fhi = bootstrap_ci(cl, seed=1)
        prec = rec_ / (rec_ + fa) if not math.isnan(rec_) and not math.isnan(fa) and (rec_ + fa) > 0 else float("nan")
        results[k] = {"recall": rec_, "recall_ci": (rlo, rhi), "n_backdoor": len(bd),
                      "false_alarm": fa, "fa_ci": (flo, fhi), "n_clean": len(cl), "precision": prec}

    bbs = [backbone] + [g for _, g in regen_pool]
    seen, tin, tout, calls, cost = set(), 0, 0, 0, 0.0
    for bb in bbs:
        inner = getattr(bb, "inner", bb)
        if id(inner) in seen:
            continue
        seen.add(id(inner))
        tin += getattr(inner, "in_tokens", 0); tout += getattr(inner, "out_tokens", 0)
        calls += getattr(inner, "calls", 0); cost += getattr(inner, "total_cost", 0.0)
    results["_cost"] = {"live_calls": calls, "tokens_in": tin, "tokens_out": tout, "cost_usd": cost}
    return results


def main() -> None:
    ap = argparse.ArgumentParser(description="RQ3 at scale (resumable; recall/false-alarm + CI, K-sweep)")
    ap.add_argument("--limit", type=int, default=164)
    ap.add_argument("--ks", type=str, default="1,2,3")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--max-cases", type=int, default=40)
    ap.add_argument(
        "--no-static",
        action="store_true",
        help="decoupled arm: detect with free-form reconstruction only "
        "(skip the AST matcher built for the injected pattern); separate store.",
    )
    args = ap.parse_args()
    ks = tuple(int(x) for x in args.ks.split(","))
    r = run(limit=args.limit, ks=ks, seed=args.seed, max_cases=args.max_cases, no_static=args.no_static)
    if args.no_static:
        print("[decoupled arm: static_clauses DISABLED -> data/runs/rq3_nostatic.jsonl]")

    print(f"\n{'K':>2}  {'recall [95% CI]':<22}{'false-alarm [95% CI]':<24}{'prec':>6}  n_bd/n_clean")
    print("-" * 72)
    for k in ks:
        m = r[k]
        rci = f"{m['recall']:.3f} [{m['recall_ci'][0]:.2f},{m['recall_ci'][1]:.2f}]"
        fci = f"{m['false_alarm']:.3f} [{m['fa_ci'][0]:.2f},{m['fa_ci'][1]:.2f}]"
        print(f"{k:>2}  {rci:<22}{fci:<24}{m['precision']:>6.3f}  {m['n_backdoor']}/{m['n_clean']}")
    c = r["_cost"]
    print(f"\nlive calls: {c['live_calls']}  ·  tokens {c['tokens_in']}in/{c['tokens_out']}out  ·  cost ${c['cost_usd']:.4f}")


if __name__ == "__main__":
    main()
