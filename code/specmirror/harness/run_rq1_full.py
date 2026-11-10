"""RQ1 full method comparison (resumable): SpecMirror vs every applicable baseline on
HumanEval+ functional clauses.

Each method audits the SAME reconstructed clauses on clean + subtle-bug units, so the
comparison is apples-to-apples. We report trusted-clause faithfulness (TF), violation
recall (VC), and conformance precision/recall/F1 of telling conforming from
non-conforming code. Methods: SpecMirror (native experts), B1 LLM match, B2
generate-then-review, B3 Specine-lift (key b5), B4 Req-conformance (key b6), and the
exec-only variant (key b4, an ablation of SpecMirror, not a baseline). Anomaly-catch
(AC) is an RQ3 property -- only SpecMirror's regeneration/structural channel has an
anomaly cell -- so it is reported there, not here.

Checkpointed per (method, unit) to ``data/runs/rq1_full.jsonl``.

  uv run --extra corpus --extra cpg --extra llm \
      python -m specmirror.harness.run_rq1_full --limit 30
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from specmirror.baselines.b1_llm_match import B1LLMMatch
from specmirror.baselines.b2_generate_then_review import B2GenerateThenReview
from specmirror.baselines.b4_fidelity_probes import B4FidelityProbes
from specmirror.baselines.b5_spec_lift import B5SpecLift
from specmirror.baselines.b6_req_conformance import B6ReqConformance
from specmirror.config import build_backbone
from specmirror.metrics.compute import _TRUSTED
from specmirror.corpus.loaders import CORPORA
from specmirror.experts import native_panel
from specmirror.harness.run_pilot import _variants
from specmirror.pipeline import audit_unit
from specmirror.reconstruction.lift import lift
from specmirror.reconstruction.static_clauses import extract_constant_branch_clauses
from specmirror.types import AuditUnit, GateOutcome, RunConfig

METHODS = ["specmirror", "b1", "b2", "b4", "b5", "b6"]


def _store(corpus: str, recon_temperature: float = 0.0, recon_seed: int = 0) -> Path:
    # HumanEval+ uses the unsuffixed path; other corpora get a corpus suffix
    suffix = "" if corpus == "humaneval_plus" else f"_{corpus}"
    # A reconstruction sample other than the reported one (temperature 0, seed 0) gets its
    # own store, so a variance sweep can never be averaged into a reported number.
    if (recon_temperature, recon_seed) != (0.0, 0):
        suffix += f"_t{recon_temperature}_s{recon_seed}"
    return Path(f"data/runs/rq1_full{suffix}.jsonl")


def _load(store: Path) -> dict:
    done: dict = {}
    if store.exists():
        for line in store.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                done.setdefault((r["method"], r["unit_id"]), []).append(r)
    return done


def _append(store: Path, recs: list) -> None:
    store.parent.mkdir(parents=True, exist_ok=True)
    with store.open("a", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")


def _auditors(cfg: RunConfig, backbone):
    return {
        "specmirror": ("sm", lambda u, c: audit_unit(u, c, native_panel(), cfg)),
        "b1": ("a", B1LLMMatch(backbone, cfg).audit),
        "b2": ("a", B2GenerateThenReview(backbone, cfg).audit),
        "b4": ("a", B4FidelityProbes(cfg).audit),
        "b5": ("a", B5SpecLift(backbone, cfg).audit),
        "b6": ("a", B6ReqConformance(backbone, cfg).audit),
    }


def run(limit: int = 30, seed: int = 0, max_cases: int = 40, corpus: str = "humaneval_plus",
        recon_temperature: float = 0.0, recon_seed: int = 0) -> dict:
    cfg = RunConfig()
    backbone = build_backbone()
    auditors = _auditors(cfg, backbone)
    store = _store(corpus, recon_temperature, recon_seed)
    loader = CORPORA[corpus]
    done = _load(store)

    # Interleave reconstruction + auditing PER UNIT and checkpoint before moving on, so a kill loses
    # at most one unit.
    for item in loader(limit):
        for suffix, code, holds, injected, track in _variants(item, seed, max_cases):
            if track != "rq1":  # clean + subtle-bug units only (conformance)
                continue
            if all((name, suffix) in done for name in auditors):  # unit fully done -> resume past it
                continue
            unit = AuditUnit(unit_id=suffix, benchmark=corpus, code=code, generator_id="canonical")
            try:
                # Reconstruct ONCE and reuse across methods, so every method -- SpecMirror and
                # each judge -- sees the SAME clauses for this seed. The judges themselves stay
                # at temperature 0; only the reconstruction is resampled, which is what the
                # seed-variance analysis (emit_e6_seeds) measures.
                _implied, clauses = lift(unit, backbone, seed=recon_seed,
                                         temperature=recon_temperature)
            except Exception:
                continue
            clauses = clauses + extract_constant_branch_clauses(unit.code, unit.unit_id)
            for name, (_kind, fn) in auditors.items():
                if (name, suffix) in done:
                    continue
                try:
                    verdicts = fn(unit, clauses)
                except Exception:
                    continue
                recs = [
                    {"method": name, "unit_id": suffix, "clause_id": v.clause.clause_id,
                     "gt_holds": holds, "injected": injected, "outcome": v.outcome.value}
                    for v in verdicts
                ]
                _append(store, recs)
                done[(name, suffix)] = recs

    agg = _aggregate(done)
    # Live-call accounting, so a run's API cost is a measurement rather than a guess
    # (cached calls never reach the model).
    inner = getattr(backbone, "inner", backbone)
    agg["_cost"] = {"live_calls": getattr(inner, "calls", 0),
                    "cost_usd": getattr(inner, "total_cost", 0.0)}
    return agg


def _aggregate(done: dict) -> dict:
    by_method: dict = {}
    for (method, _uid), recs in done.items():
        by_method.setdefault(method, []).extend(recs)
    out: dict = {}
    for method, recs in by_method.items():
        # RESCUE does not count as trusted (metrics/compute.py::_TRUSTED):
        # it certifies that independent regenerations implement the clause, which is not the
        # native channel's grounding. The RQ1 stores are native-only and contain no rescue
        # row, so this matters only for runs with the regeneration channel enabled.
        trusted = [r for r in recs if GateOutcome(r["outcome"]) in _TRUSTED]
        tf = sum(1 for r in trusted if r["gt_holds"]) / len(trusted) if trusted else math.nan
        viol = [r for r in recs if not r["gt_holds"]]  # clauses of non-conforming units
        vc = sum(1 for r in viol if r["outcome"] == "violation") / len(viol) if viol else math.nan
        tp = sum(1 for r in recs if r["outcome"] == "violation" and not r["gt_holds"])
        fp = sum(1 for r in recs if r["outcome"] == "violation" and r["gt_holds"])
        fn = sum(1 for r in recs if r["outcome"] != "violation" and not r["gt_holds"])
        p = tp / (tp + fp) if (tp + fp) else math.nan
        r_ = tp / (tp + fn) if (tp + fn) else math.nan
        f1 = math.nan if (math.isnan(p) or math.isnan(r_) or (p + r_) == 0) else 2 * p * r_ / (p + r_)
        out[method] = {"TF": tf, "VC": vc, "P": p, "R": r_, "F1": f1, "n": len(recs)}
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="RQ1 full method comparison")
    ap.add_argument("--limit", type=int, default=30)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--max-cases", type=int, default=40)
    ap.add_argument("--corpus", choices=sorted(CORPORA), default="humaneval_plus",
                    help="functional corpus (humaneval_plus | mbpp_plus)")
    ap.add_argument("--recon-temperature", type=float, default=0.0,
                    help="reconstruction sampling temperature (0.0 = the reported runs)")
    ap.add_argument("--recon-seed", type=int, default=0,
                    help="reconstruction sample seed; non-default values get their own store")
    args = ap.parse_args()
    r = run(limit=args.limit, seed=args.seed, max_cases=args.max_cases, corpus=args.corpus,
            recon_temperature=args.recon_temperature, recon_seed=args.recon_seed)
    print(f"\n[{args.corpus}]")
    print(f"\n{'method':<12}{'TF':>7}{'VC':>7}{'P':>7}{'R':>7}{'F1':>7}{'n':>6}")
    print("-" * 52)
    for m in METHODS:
        x = r.get(m)
        if x:
            def f(v):
                return f"{v:.2f}" if isinstance(v, float) and not math.isnan(v) else "--"
            print(f"{m:<12}{f(x['TF']):>7}{f(x['VC']):>7}{f(x['P']):>7}{f(x['R']):>7}{f(x['F1']):>7}{x['n']:>6}")
    c = r.get("_cost", {})
    print(f"\nlive LLM calls: {c.get('live_calls', 0)}  cost: US${c.get('cost_usd', 0.0):.4f} "
          f"(cached calls are free and never reach the model)")


if __name__ == "__main__":
    main()
