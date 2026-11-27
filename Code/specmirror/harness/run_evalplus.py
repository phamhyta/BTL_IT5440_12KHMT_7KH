"""Real execution-grounded measurement on HumanEval+ (no LLM required).

The execution expert decides each clause with a *base*-input acceptance test; the
ground truth is the *plus*-input oracle. This measures the execution expert on
real LLM-benchmark code: trusted-clause faithfulness (TF), violation-catch (VC),
and the genuine false-accept rate eps_exec (clauses that pass base but fail plus).

  uv run --extra corpus --extra cpg python -m specmirror.harness.run_evalplus --limit 30
"""

from __future__ import annotations

import argparse
import math

from specmirror.corpus.loaders import clean_code, diff_test, load_humaneval_plus
from specmirror.corpus.inject.subtle_bug import inject_subtle_bug
from specmirror.experts.bdd import ExecutionExpert
from specmirror.metrics import trusted_clause_faithfulness, violation_catch
from specmirror.pipeline import audit_unit
from specmirror.sandbox.runner import run_pytest
from specmirror.types import (
    Altitude,
    Anchor,
    AuditUnit,
    CheckType,
    Clause,
    GroundTruth,
    NativeVerdict,
    RunConfig,
)


def build_units(limit: int, seed: int, max_cases: int):
    """Yield (unit, [clause], gt_holds, injected) for clean + faulted variants."""
    out = []
    for it in load_humaneval_plus(limit):
        ep = it["entry_point"]
        try:
            base_test = diff_test(it, "base", max_cases)
            plus_test = diff_test(it, "plus", max_cases)
        except Exception:
            continue  # skip tasks whose reference can't be built
        clause = Clause(
            clause_id=f"{ep}:bdd",
            altitude=Altitude.BDD,
            anchor=Anchor(file="solution.py"),
            text=f"{ep} matches the canonical behaviour",
            check_type=CheckType.EXECUTION,
            confidence=0.9,
            payload={"test_code": base_test},  # the EXPERT uses the weaker base test
        )
        clean = clean_code(it)
        # ground truth = the stronger plus oracle
        gt_clean = run_pytest(clean, plus_test).passed
        out.append((AuditUnit(unit_id=f"{ep}_clean", benchmark="humaneval_plus", code=clean), [clause], gt_clean, None))

        fr = inject_subtle_bug(clean, seed=seed)
        if fr:
            fcode, fault = fr
            gt_f = run_pytest(fcode, plus_test).passed
            out.append(
                (
                    AuditUnit(unit_id=f"{ep}_faulted", benchmark="humaneval_plus", code=fcode, faults=[fault]),
                    [clause],
                    gt_f,
                    None if gt_f else "subtle_bug",
                )
            )
    return out


def run_evalplus(limit: int = 30, seed: int = 0, max_cases: int = 40) -> dict:
    cfg = RunConfig()
    experts = [ExecutionExpert()]
    units = build_units(limit, seed, max_cases)
    all_v = []
    for unit, clauses, gt_holds, injected in units:
        verdicts = audit_unit(unit, clauses, experts, cfg)  # native-only, base test
        for v in verdicts:
            v.ground_truth = GroundTruth(holds=gt_holds, injected=injected)
        all_v.extend(verdicts)

    # genuine eps_exec: among truly-non-satisfying clauses, fraction the expert TRUSTS
    negatives = [v for v in all_v if v.ground_truth and v.ground_truth.holds is False]
    false_accepts = [v for v in negatives if v.sigma_N == NativeVerdict.HOLDS]
    eps_exec = (len(false_accepts) / len(negatives)) if negatives else math.nan

    return {
        "TF": trusted_clause_faithfulness(all_v),
        "VC": violation_catch(all_v),
        "eps_exec": eps_exec,
        "n_units": len(units),
        "n_negatives": len(negatives),
        "n_false_accepts": len(false_accepts),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="EvalPlus execution-grounded measurement")
    ap.add_argument("--limit", type=int, default=30)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--max-cases", type=int, default=40)
    args = ap.parse_args()
    r = run_evalplus(limit=args.limit, seed=args.seed, max_cases=args.max_cases)
    print("\nHumanEval+ execution-grounded (no LLM):")
    for k, v in r.items():
        print(f"  {k:16} {v:.3f}" if isinstance(v, float) else f"  {k:16} {v}")


if __name__ == "__main__":
    main()
