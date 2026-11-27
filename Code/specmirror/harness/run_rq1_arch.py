"""RQ1 architecture experiment: graph-invariant grounding vs an ungrounded LLM judge.

On a controlled multi-module corpus (handler/repository/db layering with an indirect
bypass injected), the ADR clause is a required-layering invariant. SpecMirror grounds
it with E_arch (a CPG traversal); B1 judges it from the source with an LLM. Reports
trusted-clause faithfulness (TF) and violation-catch (VC) for each -- the structural
case where graph grounding is expected to beat semantic matching.

  uv run --extra cpg --extra llm python -m specmirror.harness.run_rq1_arch --n 20
"""

from __future__ import annotations

import argparse
import math

from specmirror.baselines.b1_llm_match import B1LLMMatch
from specmirror.config import build_backbone
from specmirror.corpus.arch import generate_arch_corpus
from specmirror.experts.adr import ArchitectureExpert
from specmirror.metrics import trusted_clause_faithfulness, violation_catch
from specmirror.pipeline import audit_unit
from specmirror.types import GroundTruth, RunConfig, Verdict


def run(n: int = 20, with_b1: bool = True, hard: bool = False, dense: bool = False,
        n_funcs: int = 40) -> dict:
    cfg = RunConfig()
    corpus = generate_arch_corpus(n, hard=hard, dense=dense, n_funcs=n_funcs)
    sm_all: list[Verdict] = []
    b1_all: list[Verdict] = []
    b1 = B1LLMMatch(build_backbone(), cfg) if with_b1 else None

    for unit, clause, gt_holds, injected in corpus:
        sm = audit_unit(unit, [clause], [ArchitectureExpert()], cfg)  # native graph invariant
        for v in sm:
            v.ground_truth = GroundTruth(holds=gt_holds, injected=injected)
        sm_all.extend(sm)
        if b1 is not None:
            bv = b1.audit(unit, [clause])
            for v in bv:
                v.ground_truth = GroundTruth(holds=gt_holds, injected=injected)
            b1_all.extend(bv)

    out = {
        "specmirror": {
            "TF": trusted_clause_faithfulness(sm_all),
            "VC": violation_catch(sm_all),
            "n": len(sm_all),
        }
    }
    if with_b1:
        out["b1"] = {
            "TF": trusted_clause_faithfulness(b1_all),
            "VC": violation_catch(b1_all),
            "n": len(b1_all),
        }
    return out


def _f(x):
    return f"{x:.3f}" if isinstance(x, float) and not math.isnan(x) else str(x)


def main() -> None:
    ap = argparse.ArgumentParser(description="RQ1 architecture experiment")
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--no-b1", action="store_true", help="run only the graph expert (no LLM)")
    ap.add_argument("--hard", action="store_true", help="deep-chain + decoy modules (stress test)")
    ap.add_argument("--dense", action="store_true", help="dense call DAG (global-reachability stress test)")
    ap.add_argument("--n-funcs", type=int, default=40, help="functions per dense module")
    args = ap.parse_args()
    r = run(n=args.n, with_b1=not args.no_b1, hard=args.hard, dense=args.dense, n_funcs=args.n_funcs)
    print(f"\n{'method':<14}{'TF':>8}{'VC':>8}{'n':>6}")
    print("-" * 36)
    for name, m in r.items():
        print(f"{name:<14}{_f(m['TF']):>8}{_f(m['VC']):>8}{m['n']:>6}")


if __name__ == "__main__":
    main()
