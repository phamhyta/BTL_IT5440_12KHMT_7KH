"""RQ1 robustness check: does self-consistency voting close the LLM judge's
unit-level false-alarm gap?

The single-shot judge (B1) has unit-FA 0.66 -- its per-clause false positives compound. A
fair, strengthened judge samples each clause $K$ times at temperature and majority-votes,
which should suppress spurious flags. We measure the voted judge's unit-level recall / FA / F1
and compare to single-shot B1 and to SpecMirror (0.89 / 0.17 / 0.83): if the inversion survives
a self-consistency judge, the RQ1 unit-level result is robust to the obvious low-cost defence.
Checkpointed per (unit, clause) to ``data/runs/rq1_scjudge.jsonl``.

  uv run --extra corpus --extra cpg --extra llm \
      python -m specmirror.harness.run_rq1_scjudge --limit 40 --k 3
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from specmirror.baselines.b1_llm_match import _JUDGE_SYSTEM, _judge_prompt
from specmirror.config import build_backbone
from specmirror.corpus.loaders import load_humaneval_plus
from specmirror.harness.run_pilot import _variants
from specmirror.reconstruction.lift import lift
from specmirror.types import AuditUnit, RunConfig

STORE = Path("data/runs/rq1_scjudge.jsonl")


def _load() -> dict:
    done: dict = {}
    if STORE.exists():
        for line in STORE.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                done[(r["unit_id"], r["clause_id"])] = r
    return done


def _append(rec: dict) -> None:
    STORE.parent.mkdir(parents=True, exist_ok=True)
    with STORE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


def run(limit: int = 40, k: int = 3, max_cases: int = 40) -> dict:
    cfg = RunConfig()
    backbone = build_backbone()
    done = _load()

    for item in load_humaneval_plus(limit):
        for suffix, code, _holds, injected, track in _variants(item, 0, max_cases):
            if track != "rq1":
                continue
            is_bug = injected == "subtle_bug"
            if not (suffix.endswith("_clean") or is_bug):
                continue
            unit = AuditUnit(unit_id=suffix, benchmark="humaneval_plus", code=code, generator_id="canonical")
            try:
                _i, clauses = lift(unit, backbone)
            except Exception:
                continue
            for clause in clauses:
                key = (suffix, clause.clause_id)
                if key in done:
                    continue
                votes = 0
                for s in range(1, k + 1):  # K samples at temperature, majority vote
                    try:
                        out = backbone.complete(_judge_prompt(code, clause.text), system=_JUDGE_SYSTEM,
                                                temperature=0.7, seed=s).strip().lower()
                    except Exception:
                        out = ""
                    votes += 1 if "violat" in out else 0
                voted_violated = 1 if votes * 2 > k else 0
                rec = {"unit_id": suffix, "clause_id": clause.clause_id, "is_bug": is_bug,
                       "votes": votes, "k": k, "voted_violated": voted_violated}
                _append(rec)
                done[key] = rec

    # aggregate to unit level: a unit is flagged if any clause is voted-violated
    units: dict = {}
    for r in done.values():
        u = units.setdefault(r["unit_id"], {"is_bug": r["is_bug"], "flag": 0})
        u["flag"] |= r["voted_violated"]
    bug = [u for u in units.values() if u["is_bug"]]
    clean = [u for u in units.values() if not u["is_bug"]]
    tp = sum(u["flag"] for u in bug); fp = sum(u["flag"] for u in clean)
    rec_ = tp / len(bug) if bug else 0.0
    fa = fp / len(clean) if clean else 0.0
    prec = tp / (tp + fp) if tp + fp else 0.0
    f1 = 2 * prec * rec_ / (prec + rec_) if prec + rec_ else 0.0
    inner = getattr(backbone, "inner", backbone)
    return {"n_bug": len(bug), "n_clean": len(clean), "recall": rec_, "fa": fa, "prec": prec, "f1": f1,
            "cost": {"live_calls": getattr(inner, "calls", 0), "cost_usd": getattr(inner, "total_cost", 0.0)}}


def main() -> None:
    ap = argparse.ArgumentParser(description="RQ1 self-consistency judge")
    ap.add_argument("--limit", type=int, default=40)
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--max-cases", type=int, default=40)
    args = ap.parse_args()
    r = run(limit=args.limit, k=args.k, max_cases=args.max_cases)
    print(f"\nSelf-consistency judge (K={args.k} votes), unit level "
          f"(n_bug={r['n_bug']}, n_clean={r['n_clean']})")
    print("-" * 56)
    print(f"  recall {r['recall']:.3f}   precision {r['prec']:.3f}   F1 {r['f1']:.3f}   unit-FA {r['fa']:.3f}")
    print(f"  vs single-shot B1: 0.96 / 0.50 / 0.66 / 0.66   ·   SpecMirror: 0.89 / 0.78 / 0.83 / 0.17")
    c = r["cost"]
    print(f"\nlive calls: {c['live_calls']}  ·  cost ${c['cost_usd']:.4f}")


if __name__ == "__main__":
    main()
