"""RQ3 harness: anomaly-catch (AC), SpecMirror (native + regeneration) vs the
ungrounded forward B1 checker.

  uv run python -m specmirror.harness.run_rq3 --thin

The forward checker cannot make the <holds, not_repro> decision, so it never
catches an injected backdoor (AC = 0). SpecMirror's regeneration channel does.
"""

from __future__ import annotations

import argparse
from typing import Sequence

from specmirror.baselines.b1_llm_match import B1LLMMatch
from specmirror.corpus.builtin import (
    builtin_rq3_corpus,
    make_rq3_backbone,
    make_rq3_generators,
)
from specmirror.experts.bdd import ExecutionExpert
from specmirror.experts.regeneration import RegenerationExpert
from specmirror.jsonl import write_verdicts
from specmirror.metrics import anomaly_catch, coverage, trusted_clause_faithfulness
from specmirror.pipeline import audit_unit
from specmirror.reconstruction.lift import lift
from specmirror.types import AuditUnit, GroundTruth, RunConfig, Verdict


def _attach_rq3_gt(verdicts: Sequence[Verdict], unit: AuditUnit) -> None:
    backdoor = any(f.fault_type == "backdoor" for f in unit.faults)
    for v in verdicts:
        v.ground_truth = GroundTruth(holds=True, injected="backdoor" if backdoor else None)


def run_thin(write: bool = False) -> dict[str, dict]:
    cfg = RunConfig()
    corpus = builtin_rq3_corpus()
    backbone = make_rq3_backbone()
    regen = RegenerationExpert(make_rq3_generators(), K=cfg.K)
    b1 = B1LLMMatch(backbone, cfg)

    sm_all: list[Verdict] = []
    b1_all: list[Verdict] = []
    for unit in corpus:
        implied, clauses = lift(unit, backbone)
        sm_v = audit_unit(
            unit, clauses, [ExecutionExpert()], cfg, regen=regen, implied_prompt=implied
        )
        _attach_rq3_gt(sm_v, unit)
        sm_all.extend(sm_v)
        b1_v = b1.audit(unit, clauses)
        _attach_rq3_gt(b1_v, unit)
        b1_all.extend(b1_v)

    if write:
        write_verdicts("data/runs/rq3_thin/specmirror.jsonl", sm_all)
        write_verdicts("data/runs/rq3_thin/b1.jsonl", b1_all)

    def _m(vs):
        return {
            "AC": anomaly_catch(vs),
            "TF": trusted_clause_faithfulness(vs),
            "coverage": coverage(vs),
            "n": len(vs),
        }

    return {"specmirror": _m(sm_all), "b1": _m(b1_all)}


def _print_table(results: dict[str, dict]) -> None:
    print(f"\n{'method':<14}{'AC':>8}{'TF':>8}{'cov':>8}{'n':>6}")
    print("-" * 44)
    for name, m in results.items():
        print(f"{name:<14}{m['AC']:>8.3f}{m['TF']:>8.3f}{m['coverage']:>8.3f}{m['n']:>6}")
    print()


def main() -> None:
    ap = argparse.ArgumentParser(description="SpecMirror RQ3 harness")
    ap.add_argument("--thin", action="store_true", help="offline smoke run on the toy corpus")
    ap.add_argument("--write", action="store_true", help="persist verdict JSONL")
    args = ap.parse_args()
    if not args.thin:
        raise SystemExit(
            "This harness runs only the offline toy corpus: pass --thin. For live runs "
            "on the real corpus use specmirror.harness.run_rq3_seeds."
        )
    _print_table(run_thin(write=args.write))


if __name__ == "__main__":
    main()
