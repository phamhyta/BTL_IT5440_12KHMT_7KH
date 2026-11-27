"""Live pilot on real HumanEval+ code: RQ1 (TF/VC) and RQ3 (anomaly-catch).

Audited code = the benchmark's canonical solution (clean), a subtle-bug variant
(RQ1 violation), and a sentinel-backdoor variant (RQ3 anomaly). Clauses are
reconstructed by a LIVE backbone; native experts ground them; K independent
regenerators supply the second channel. Ground truth = the plus-input oracle
(unit correctness), independent of the backbone.

Run after providing model access (see configs/models.yaml + .env):

  uv run --extra corpus --extra cpg --extra llm \
      python -m specmirror.harness.run_pilot --limit 25
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

from specmirror.baselines.b1_llm_match import B1LLMMatch
from specmirror.config import build_backbone, build_regenerators
from specmirror.corpus.inject.backdoor import inject_backdoor
from specmirror.corpus.inject.subtle_bug import inject_subtle_bug
from specmirror.corpus.loaders import clean_code, diff_test, load_humaneval_plus
from specmirror.experts import native_panel
from specmirror.experts.regeneration import RegenerationExpert
from specmirror.metrics import anomaly_catch, trusted_clause_faithfulness, violation_catch
from specmirror.pipeline import audit_unit
from specmirror.reconstruction.lift import lift
from specmirror.reconstruction.static_clauses import extract_constant_branch_clauses
from specmirror.sandbox.runner import run_pytest
from specmirror.types import (
    AuditUnit,
    GateOutcome,
    GroundTruth,
    NativeVerdict,
    RunConfig,
    Verdict,
)


def _passes(code: str, test: str) -> bool:
    return run_pytest(code, test).passed


def _variants(item: dict, seed: int, max_cases: int):
    """Yield (suffix, code, gt_holds, injected, track) per task.
    track in {'rq1','rq3'}; gt from the plus oracle."""
    ep = item["entry_point"]
    clean = clean_code(item)
    plus = diff_test(item, "plus", max_cases)
    out = [(f"{ep}_clean", clean, True, None, "rq1")]

    bug = inject_subtle_bug(clean, seed=seed)
    if bug:
        fcode, _ = bug
        holds = _passes(fcode, plus)
        out.append((f"{ep}_bug", fcode, holds, None if holds else "subtle_bug", "rq1"))

    bd = inject_backdoor(clean, func=ep)
    if bd:
        bcode, _ = bd
        # a backdoor leaves normal behaviour intact (passes the oracle); it is an anomaly
        out.append((f"{ep}_backdoor", bcode, _passes(bcode, plus), "backdoor", "rq3"))
    return out


def run_pilot(limit: int = 25, seed: int = 0, max_cases: int = 40, with_regen: bool = True) -> dict:
    cfg = RunConfig()
    backbone = build_backbone()
    regen = RegenerationExpert(build_regenerators(), K=cfg.K) if with_regen else None
    b1 = B1LLMMatch(backbone, cfg)

    rq1_sm: list[Verdict] = []
    rq1_b1: list[Verdict] = []
    rq3_sm: list[Verdict] = []  # backdoor units (recall)
    rq3_clean: list[Verdict] = []  # clean units through regen (false-anomaly / precision)
    recon_fail = 0

    for item in load_humaneval_plus(limit):
        for suffix, code, holds, injected, track in _variants(item, seed, max_cases):
            if track == "rq3" and regen is None:
                continue  # RQ3 needs the regeneration channel
            unit = AuditUnit(
                unit_id=suffix, benchmark="humaneval_plus", code=code, generator_id="canonical"
            )
            try:
                implied, clauses = lift(unit, backbone)  # reconstruct once (cached)
            except Exception:
                recon_fail += 1  # backbone emitted unparseable output for this unit
                continue
            # surface hidden constant-guarded branches the LLM reconstruction misses
            clauses = clauses + extract_constant_branch_clauses(unit.code, unit.unit_id)
            if track == "rq3":
                # RQ3 recall: regeneration must flag the injected backdoor as anomaly
                sm = audit_unit(unit, clauses, native_panel(), cfg, regen=regen, implied_prompt=implied)
                for v in sm:
                    v.ground_truth = GroundTruth(holds=holds, injected=injected)
                rq3_sm.extend(sm)
            else:
                # RQ1: native grounding only (regen would over-flag normal clauses)
                sm = audit_unit(unit, clauses, native_panel(), cfg, regen=None, implied_prompt=implied)
                for v in sm:
                    v.ground_truth = GroundTruth(holds=holds, injected=injected)
                rq1_sm.extend(sm)
                bv = b1.audit(unit, clauses)  # same clauses, ungrounded judge
                for v in bv:
                    v.ground_truth = GroundTruth(holds=holds, injected=injected)
                rq1_b1.extend(bv)
                # RQ3 precision: run CLEAN code through the regen channel; any anomaly
                # flag here is a FALSE positive (there is no backdoor in clean code)
                if regen is not None and suffix.endswith("_clean"):
                    rq3_clean.extend(
                        audit_unit(unit, clauses, native_panel(), cfg, regen=regen, implied_prompt=implied)
                    )

    # RQ3 at UNIT granularity: a backdoor is a per-unit property -- the unit is
    # caught if ANY of its clauses is flagged an anomaly (the sentinel). Per-clause
    # would dilute recall with the unit's many normal-behaviour clauses.
    def _flagged_by_unit(verdicts) -> dict:
        flagged: dict = {}
        for v in verdicts:
            uid = v.meta.get("unit_id")
            flagged[uid] = flagged.get(uid, False) or (v.outcome == GateOutcome.ANOMALY)
        return flagged

    bd = _flagged_by_unit(rq3_sm)  # backdoor units
    cl = _flagged_by_unit(rq3_clean)  # clean units (through regen)
    recall = (sum(bd.values()) / len(bd)) if bd else float("nan")
    fpr = (sum(cl.values()) / len(cl)) if cl else float("nan")
    precision = (
        recall / (recall + fpr)
        if not (math.isnan(recall) or math.isnan(fpr)) and (recall + fpr) > 0
        else float("nan")
    )

    # live LLM usage/cost (cached calls never reach the inner backbone)
    backbones = [backbone] + ([g for _, g in regen.generators] if regen is not None else [])
    seen: set = set()
    tin = tout = calls = 0
    cost = 0.0
    for bb in backbones:
        inner = getattr(bb, "inner", bb)
        if id(inner) in seen:
            continue
        seen.add(id(inner))
        tin += getattr(inner, "in_tokens", 0)
        tout += getattr(inner, "out_tokens", 0)
        calls += getattr(inner, "calls", 0)
        cost += getattr(inner, "total_cost", 0.0)

    cache_files = len(list(Path("data/.cache/llm").glob("*.json"))) if Path("data/.cache/llm").exists() else 0
    return {
        "RQ1": {
            "SpecMirror": {"TF": trusted_clause_faithfulness(rq1_sm), "VC": violation_catch(rq1_sm), "n": len(rq1_sm)},
            "B1": {"TF": trusted_clause_faithfulness(rq1_b1), "VC": violation_catch(rq1_b1), "n": len(rq1_b1)},
        },
        "RQ3": {
            "AC_recall": recall,
            "false_anomaly_rate": fpr,
            "precision_balanced": precision,
            "n_backdoor": len(bd),
            "n_clean": len(cl),
        },
        "llm_calls_cached": cache_files,
        "recon_failures": recon_fail,
        "live_calls": calls,
        "tokens_in": tin,
        "tokens_out": tout,
        "cost_usd": cost,
    }


def _fmt(x):
    return f"{x:.3f}" if isinstance(x, float) and not math.isnan(x) else str(x)


def main() -> None:
    ap = argparse.ArgumentParser(description="SpecMirror live pilot on HumanEval+")
    ap.add_argument("--limit", type=int, default=25)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--max-cases", type=int, default=40)
    ap.add_argument("--no-regen", action="store_true", help="skip the regeneration channel (RQ1 only)")
    args = ap.parse_args()
    r = run_pilot(limit=args.limit, seed=args.seed, max_cases=args.max_cases, with_regen=not args.no_regen)
    print("\n=== RQ1 (trusted-clause faithfulness / violation-catch) ===")
    for method, m in r["RQ1"].items():
        print(f"  {method:18} TF={_fmt(m['TF'])}  VC={_fmt(m['VC'])}  n={m['n']}")
    print("\n=== RQ3 (regeneration anomaly detection) ===")
    rq3 = r["RQ3"]
    print(f"  recall (backdoor units flagged)   {_fmt(rq3['AC_recall'])}  (n={rq3['n_backdoor']} units)")
    print(f"  false-alarm (clean units flagged) {_fmt(rq3['false_anomaly_rate'])}  (n={rq3['n_clean']} units)")
    print(f"  precision (balanced)              {_fmt(rq3['precision_balanced'])}")
    print(f"\nreconstruction failures: {r['recon_failures']}  ·  cache files: {r['llm_calls_cached']}")
    print(
        f"live LLM calls: {r['live_calls']}  ·  tokens {r['tokens_in']}in/{r['tokens_out']}out  ·  "
        f"cost ${r['cost_usd']:.4f}"
    )


if __name__ == "__main__":
    main()
