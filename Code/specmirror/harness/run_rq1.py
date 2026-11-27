"""RQ1 harness: trusted-clause faithfulness (TF) and violation-catch (VC),
SpecMirror (native, execution expert) vs the ungrounded B1 LLM-match baseline.

  uv run python -m specmirror.harness.run_rq1 --thin

The ``--thin`` path runs fully offline on the built-in toy corpus with the toy
backbone, to verify the end-to-end plumbing and exhibit the RQ1 contrast. Live runs
on the real corpus with a litellm backbone use ``run_pilot`` / ``run_rq1_full``; the
per-method loop is identical.
"""

from __future__ import annotations

import argparse
from typing import Optional, Sequence

from specmirror.auditors import SpecMirrorAuditor
from specmirror.baselines.b1_llm_match import B1LLMMatch
from specmirror.corpus.builtin import builtin_thin_corpus, make_toy_backbone
from specmirror.experts.bdd import ExecutionExpert
from specmirror.jsonl import write_verdicts
from specmirror.llm.backbone import Backbone
from specmirror.metrics import (
    coverage,
    trusted_clause_faithfulness,
    violation_catch,
)
from specmirror.reconstruction.lift import lift
from specmirror.types import AuditUnit, GroundTruth, RunConfig, Verdict


def _attach_thin_gt(verdicts: Sequence[Verdict], unit: AuditUnit) -> None:
    """Join ground truth for the single-clause toy corpus: a faulted unit's clause
    does not hold and is an injected subtle_bug; a clean unit's clause holds."""
    faulted = any(f.fault_type == "subtle_bug" for f in unit.faults)
    for v in verdicts:
        v.ground_truth = GroundTruth(
            holds=not faulted, injected="subtle_bug" if faulted else None
        )


def run_methods(
    corpus: Sequence[AuditUnit],
    backbone: Backbone,
    cfg: RunConfig,
    *,
    attach_gt=_attach_thin_gt,
    run_dir: Optional[str] = None,
) -> dict[str, dict]:
    """Run SpecMirror(exec) and B1 over the corpus; return per-method metrics."""
    auditors = {
        "specmirror": SpecMirrorAuditor([ExecutionExpert()], cfg),
        "b1": B1LLMMatch(backbone, cfg),
    }
    results: dict[str, dict] = {}
    for name, auditor in auditors.items():
        all_v: list[Verdict] = []
        for unit in corpus:
            _implied, clauses = lift(unit, backbone)
            verdicts = auditor.audit(unit, clauses)
            attach_gt(verdicts, unit)
            all_v.extend(verdicts)
        if run_dir:
            write_verdicts(f"{run_dir}/rq1_{name}.jsonl", all_v)
        results[name] = {
            "TF": trusted_clause_faithfulness(all_v),
            "VC": violation_catch(all_v),
            "coverage": coverage(all_v),
            "n": len(all_v),
        }
    return results


def run_thin(write: bool = False) -> dict[str, dict]:
    cfg = RunConfig()
    return run_methods(
        builtin_thin_corpus(),
        make_toy_backbone(),
        cfg,
        run_dir="data/runs/rq1_thin" if write else None,
    )


def _print_table(results: dict[str, dict]) -> None:
    print(f"\n{'method':<14}{'TF':>8}{'VC':>8}{'cov':>8}{'n':>6}")
    print("-" * 44)
    for name, m in results.items():
        print(f"{name:<14}{m['TF']:>8.3f}{m['VC']:>8.3f}{m['coverage']:>8.3f}{m['n']:>6}")
    print()


def main() -> None:
    ap = argparse.ArgumentParser(description="SpecMirror RQ1 harness")
    ap.add_argument("--thin", action="store_true", help="offline smoke run on the toy corpus")
    ap.add_argument("--write", action="store_true", help="persist verdict JSONL")
    args = ap.parse_args()
    if not args.thin:
        raise SystemExit(
            "This harness runs only the offline toy corpus: pass --thin. For a live run "
            "on the real corpus use specmirror.harness.run_rq1_full."
        )
    results = run_thin(write=args.write)
    _print_table(results)


if __name__ == "__main__":
    main()
