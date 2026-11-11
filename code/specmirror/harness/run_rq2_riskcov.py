"""RQ2 (resumable): SpecMirror's selective-prediction risk-coverage / AURC.

SpecMirror abstains on clauses no channel grounds. We measure how good that deferral
is: audit the native panel on HumanEval+ clean+bug clauses, record each verdict's
groundedness (gnd) and whether its conformance prediction is wrong, then sweep the
admission threshold over gnd. AURC (mean selective risk over coverage) low means
confidence defers the errors; ``full_risk`` is the risk an unselective method (no
abstention) carries. Native-only -> no live LLM calls beyond cache-warm reconstruction.
Checkpointed to ``data/runs/rq2_riskcov.jsonl``.

  uv run --extra corpus --extra cpg --extra llm \
      python -m specmirror.harness.run_rq2_riskcov --limit 40
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from specmirror.config import build_backbone
from specmirror.corpus.loaders import load_humaneval_plus
from specmirror.experts import native_panel
from specmirror.harness.run_pilot import _variants
from specmirror.metrics import risk_coverage
from specmirror.pipeline import audit_unit
from specmirror.reconstruction.lift import lift
from specmirror.reconstruction.static_clauses import extract_constant_branch_clauses
from specmirror.types import AuditUnit, GateOutcome, RunConfig

STORE = Path("data/runs/rq2_riskcov.jsonl")


def _load() -> dict:
    done: dict = {}
    if STORE.exists():
        for line in STORE.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                done[r["unit_id"]] = done.get(r["unit_id"], []) + [r]
    return done


def _append(recs: list) -> None:
    STORE.parent.mkdir(parents=True, exist_ok=True)
    with STORE.open("a", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")


def run(limit: int = 40, seed: int = 0, max_cases: int = 40) -> dict:
    cfg = RunConfig()
    backbone = build_backbone()
    done = _load()

    for item in load_humaneval_plus(limit):
        for suffix, code, holds, _injected, track in _variants(item, seed, max_cases):
            if track != "rq1" or suffix in done:
                continue
            unit = AuditUnit(unit_id=suffix, benchmark="humaneval_plus", code=code, generator_id="canonical")
            try:
                _i, clauses = lift(unit, backbone)
            except Exception:
                continue
            clauses = clauses + extract_constant_branch_clauses(unit.code, unit.unit_id)
            verdicts = audit_unit(unit, clauses, native_panel(), cfg)
            recs = []
            for v in verdicts:
                pred_viol = v.outcome == GateOutcome.VIOLATION
                error = pred_viol != (not holds)  # wrong conformance call
                recs.append({"unit_id": suffix, "clause_id": v.clause.clause_id,
                             "gnd": v.gnd, "error": int(error)})
            _append(recs)
            done[suffix] = recs

    items = [(r["gnd"], bool(r["error"])) for recs in done.values() for r in recs]
    rc = risk_coverage(items)
    return {"aurc": rc["aurc"], "full_risk": rc["full_risk"], "n": len(items)}


def main() -> None:
    ap = argparse.ArgumentParser(description="RQ2 risk-coverage / AURC")
    ap.add_argument("--limit", type=int, default=40)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--max-cases", type=int, default=40)
    args = ap.parse_args()
    r = run(limit=args.limit, seed=args.seed, max_cases=args.max_cases)
    print(f"\nRQ2 selective prediction (N={r['n']} clauses)")
    print(f"  AURC (mean selective risk)        {r['aurc']:.3f}")
    print(f"  full-coverage risk (no abstain)   {r['full_risk']:.3f}")
    print(f"  -> deferral cuts risk by {100 * (1 - r['aurc'] / r['full_risk']):.0f}% vs unselective"
          if r["full_risk"] else "")


if __name__ == "__main__":
    main()
