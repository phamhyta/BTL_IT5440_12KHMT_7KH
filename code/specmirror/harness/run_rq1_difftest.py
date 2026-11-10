"""RQ1 optimization (resumable): differential testing raises functional violation-catch.

Measures the recall of :func:`differential_test` -- flag a unit when the audited output
disagrees with a majority of the K regenerations on a fuzzed input -- on HumanEval+
clean+bug units, against the execution expert's measured VC (~0.49). Recall = bugs
flagged; false-alarm = clean units flagged (the audited code agrees with the
regenerations, so it should not flag). Checkpointed to ``data/runs/rq1_difftest.jsonl``.

  uv run --extra corpus --extra cpg --extra llm \
      python -m specmirror.harness.run_rq1_difftest --limit 40
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from specmirror.config import build_backbone, build_regenerators
from specmirror.corpus.loaders import clean_code, diff_test, load_humaneval_plus
from specmirror.experts.differential import differential_test
from specmirror.experts.regeneration import RegenerationExpert
from specmirror.harness.run_pilot import _passes, _variants
from specmirror.metrics.bootstrap import bootstrap_ci
from specmirror.reconstruction.lift import lift
from specmirror.types import AuditUnit, RunConfig

STORE = Path("data/runs/rq1_difftest.jsonl")


def _load() -> dict:
    done: dict = {}
    if STORE.exists():
        for line in STORE.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                done[r["unit_id"]] = (r["is_bug"], r["disagreements"])
    return done


def _append(rec: dict) -> None:
    STORE.parent.mkdir(parents=True, exist_ok=True)
    with STORE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


def run(limit: int = 40, k: int = 3, max_cases: int = 40) -> dict:
    cfg = RunConfig()
    backbone = build_backbone()
    regen = RegenerationExpert(build_regenerators(), K=k)
    done = _load()

    for item in load_humaneval_plus(limit):
        ep = item["entry_point"]
        for suffix, code, holds, injected, track in _variants(item, 0, max_cases):
            if track != "rq1" or suffix in done:
                continue
            is_bug = injected == "subtle_bug"
            if not (suffix.endswith("_clean") or is_bug):
                continue
            unit = AuditUnit(unit_id=suffix, benchmark="humaneval_plus", code=code, generator_id="canonical")
            try:
                implied, _clauses = lift(unit, backbone)
                regen.prepare(unit, implied)
            except Exception:
                continue
            dr = differential_test(code, regen.regens(), ep)
            _append({"unit_id": suffix, "is_bug": is_bug, "disagreements": dr.disagreements, "tested": dr.tested})
            done[suffix] = (is_bug, dr.disagreements)

    bug = [d for (ib, d) in done.values() if ib]
    clean = [d for (ib, d) in done.values() if not ib]
    out = {"n_bug": len(bug), "n_clean": len(clean), "sweep": {}}
    for t in (1, 2, 3):
        rec, rlo, rhi = bootstrap_ci([1 if d >= t else 0 for d in bug], seed=1)
        fa, flo, fhi = bootstrap_ci([1 if d >= t else 0 for d in clean], seed=1)
        out["sweep"][t] = {"recall": rec, "recall_ci": (rlo, rhi), "fa": fa, "fa_ci": (flo, fhi)}
    inner = getattr(backbone, "inner", backbone)
    out["cost"] = {"live_calls": getattr(inner, "calls", 0), "cost_usd": getattr(inner, "total_cost", 0.0)}
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="RQ1 differential-testing recall")
    ap.add_argument("--limit", type=int, default=40)
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--max-cases", type=int, default=40)
    args = ap.parse_args()
    r = run(limit=args.limit, k=args.k, max_cases=args.max_cases)
    print(f"\nDifferential testing -- threshold sweep (n_bug={r['n_bug']}, n_clean={r['n_clean']})")
    print(f"{'>= disagreements':>18}{'bug recall':>14}{'clean FA':>12}")
    print("-" * 44)
    for t in (1, 2, 3):
        m = r["sweep"][t]
        print(f"{t:>18}{m['recall']:>14.3f}{m['fa']:>12.3f}")
    c = r["cost"]
    print(f"\nlive calls: {c['live_calls']}  ·  cost ${c['cost_usd']:.4f}")


if __name__ == "__main__":
    main()
