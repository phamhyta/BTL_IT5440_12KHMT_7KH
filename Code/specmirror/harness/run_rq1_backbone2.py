"""Is SpecMirror's verdict specific to ONE reconstruction backbone?

SpecMirror's only LLM dependency on functional clauses is the reconstruction (lift); the experts that
decide are execution (sandbox) and the graph invariant -- no model calls. So swapping ONLY the
reconstruction backbone isolates whether the result rides on a particular model. We re-run the
unit-level SpecMirror analysis with a SECOND, distinct-family backbone (GPT-4o-mini via OpenRouter,
``backbone2`` in models.yaml) and compare to the default DeepSeek-V3 column. If the unit recall / F1 /
false-alarm hold, the reconstruction -- and the inversion -- are backbone-robust.

Checkpointed per unit to ``data/runs/rq1_backbone2_<corpus>.jsonl``.

  uv run --extra corpus --extra cpg --extra llm \
      python -m specmirror.harness.run_rq1_backbone2 --corpus humaneval_plus --limit 200
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from specmirror.config import build_backbone
from specmirror.corpus.loaders import CORPORA
from specmirror.experts import native_panel
from specmirror.harness.run_pilot import _variants
from specmirror.pipeline import audit_unit
from specmirror.reconstruction.lift import lift
from specmirror.reconstruction.static_clauses import extract_constant_branch_clauses
from specmirror.types import AuditUnit, GateOutcome, RunConfig


def _store(corpus: str) -> Path:
    return Path(f"data/runs/rq1_backbone2_{corpus}.jsonl")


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


def run(limit: int = 200, seed: int = 0, max_cases: int = 40, corpus: str = "humaneval_plus") -> dict:
    cfg = RunConfig()
    backbone = build_backbone(key="backbone2")  # the SECOND reconstruction backbone
    store = _store(corpus)
    done = _load(store)
    panel = native_panel()

    for item in CORPORA[corpus](limit):
        for suffix, code, holds, injected, track in _variants(item, seed, max_cases):
            if track != "rq1" or suffix in done:
                continue
            is_bug = injected == "subtle_bug"
            if not (suffix.endswith("_clean") or is_bug):
                continue
            unit = AuditUnit(unit_id=suffix, benchmark=corpus, code=code, generator_id="canonical")
            try:
                _implied, clauses = lift(unit, backbone)  # reconstruction by backbone2
            except Exception:
                continue
            clauses = clauses + extract_constant_branch_clauses(unit.code, unit.unit_id)
            try:
                verdicts = audit_unit(unit, clauses, panel, cfg)
            except Exception:
                continue
            flagged = 1 if any(v.outcome == GateOutcome.VIOLATION for v in verdicts) else 0
            rec = {"unit_id": suffix, "is_bug": is_bug, "flagged": flagged, "n_clauses": len(clauses)}
            _append(store, rec)
            done[suffix] = rec

    bug = [r for r in done.values() if r["is_bug"]]
    clean = [r for r in done.values() if not r["is_bug"]]
    tp = sum(r["flagged"] for r in bug); fp = sum(r["flagged"] for r in clean)
    rec_ = tp / len(bug) if bug else 0.0
    fa = fp / len(clean) if clean else 0.0
    prec = tp / (tp + fp) if tp + fp else 0.0
    f1 = 2 * prec * rec_ / (prec + rec_) if prec + rec_ else 0.0
    return {"n_bug": len(bug), "n_clean": len(clean), "recall": rec_, "prec": prec, "f1": f1, "fa": fa}


def main() -> None:
    ap = argparse.ArgumentParser(description="Second reconstruction backbone (SpecMirror)")
    ap.add_argument("--limit", type=int, default=200)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--max-cases", type=int, default=40)
    ap.add_argument("--corpus", choices=sorted(CORPORA), default="humaneval_plus")
    args = ap.parse_args()
    r = run(limit=args.limit, seed=args.seed, max_cases=args.max_cases, corpus=args.corpus)
    print(f"\nSpecMirror with backbone2 (GPT-4o-mini reconstruction) on {args.corpus}, unit level "
          f"(n_bug={r['n_bug']}, n_clean={r['n_clean']})")
    print("-" * 60)
    print(f"  recall {r['recall']:.2f}   precision {r['prec']:.2f}   F1 {r['f1']:.2f}   unit-FA {r['fa']:.2f}")
    ref = {"humaneval_plus": "DeepSeek-V3: 0.89 / 0.78 / 0.83 / 0.17",
           "mbpp_plus": "DeepSeek-V3: 0.82 / 0.70 / 0.75 / 0.21"}.get(args.corpus, "")
    if ref:
        print(f"  reference {ref}")


if __name__ == "__main__":
    main()
