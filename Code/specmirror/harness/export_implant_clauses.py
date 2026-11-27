"""Label which clauses of an injected unit actually bear the implant.

Motivation. ``emit_ksweep`` estimates the reproduction probability delta by pooling every clause
of every injected unit. But eq:regenmiss's delta is the probability that an independent
regeneration reproduces the *implanted* behaviour, and most clauses of a backdoored unit
state the function's ordinary, intended behaviour -- which a regeneration reproduces
precisely because it is correct. Pooling them biases delta UPWARD, which
is why the binomial curve sits below the measured recall at every K.

Definition: a clause is implant-bearing when its acceptance test
FAILS on the injected code and PASSES on the clean original of the same task. Both
versions ship with the corpus, so this is a measurement rather than a judgement -- the
same move ``export_clause_witnesses`` makes for the RQ1 clause labels.

Three outcomes are recorded, not two, because "not implant-bearing" conflates two very
different clauses:
  implant   -- fails on injected, passes on clean: the clause the backdoor breaks.
  intended  -- passes on both: ordinary behaviour, which is what inflates the pooled delta.
  unusable  -- fails on clean (the generated test is wrong about the original), or errors
               on either side. These decide nothing and are excluded from delta rather
               than silently counted as "intended".

Clauses come from ``lift`` replayed over the same corpus ``run_rq3_seeds`` audits, so the
clause ids line up with ``data/runs/rq3_delta.jsonl`` exactly. Every reconstruction is a
cache hit, so this costs no API calls.

  uv run --extra corpus --extra cpg --extra llm python -m specmirror.harness.export_implant_clauses
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from specmirror.config import build_backbone
from specmirror.corpus.loaders import clean_code, load_humaneval_plus
from specmirror.harness.run_pilot import _variants
from specmirror.reconstruction.lift import lift
from specmirror.sandbox.runner import run_pytest
from specmirror.types import AuditUnit

OUT = Path("data/labels/implant_clauses.jsonl")


def _classify(test_code: str, injected: str, clean: str, *, timeout_s: int = 15) -> tuple[str, dict]:
    """Run one clause's acceptance test against both versions of the task."""
    on_inj = run_pytest(injected, test_code, timeout_s=timeout_s)
    on_cln = run_pytest(clean, test_code, timeout_s=timeout_s)
    ev = {
        "injected": {"passed": on_inj.passed, "tests": on_inj.tests, "failures": on_inj.failures,
                     "errors": on_inj.errors, "timed_out": on_inj.timed_out},
        "clean": {"passed": on_cln.passed, "tests": on_cln.tests, "failures": on_cln.failures,
                  "errors": on_cln.errors, "timed_out": on_cln.timed_out},
    }
    # A test that never ran decides nothing on either side.
    if on_inj.tests == 0 or on_cln.tests == 0 or on_inj.timed_out or on_cln.timed_out:
        return "unusable", ev
    if not on_cln.passed:
        return "unusable", ev  # the generated test is wrong about the ORIGINAL
    return ("implant" if not on_inj.passed else "intended"), ev


def run(limit: int = 164, max_cases: int = 40, timeout_s: int = 15) -> dict:
    backbone = build_backbone()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if OUT.exists():
        for line in OUT.read_text(encoding="utf-8").splitlines():
            if line.strip():
                done.add(json.loads(line)["clause_id"])

    counts = {"implant": 0, "intended": 0, "unusable": 0}
    with OUT.open("a", encoding="utf-8") as fh:
        for item in load_humaneval_plus(limit):
            clean = clean_code(item)
            for suffix, code, _h, _inj, track in _variants(item, 0, max_cases):
                if track != "rq3":  # the backdoor variants rq3_delta is measured on
                    continue
                unit = AuditUnit(unit_id=suffix, benchmark="humaneval_plus", code=code,
                                 generator_id="canonical")
                try:
                    _implied, clauses = lift(unit, backbone)
                except Exception:
                    continue
                for c in clauses:
                    if c.clause_id in done:
                        continue
                    test_code = c.payload.get("test_code")
                    if not test_code:
                        continue
                    label, ev = _classify(test_code, code, clean, timeout_s=timeout_s)
                    counts[label] += 1
                    fh.write(json.dumps({
                        "clause_id": c.clause_id, "unit_id": suffix, "label": label,
                        "entry_point": item["entry_point"], "evidence": ev,
                    }) + "\n")
                    fh.flush()
    return counts


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--limit", type=int, default=164)
    ap.add_argument("--max-cases", type=int, default=40)
    ap.add_argument("--timeout-s", type=int, default=15)
    a = ap.parse_args()
    counts = run(limit=a.limit, max_cases=a.max_cases, timeout_s=a.timeout_s)
    total = sum(counts.values()) or 1
    print(f"\nwrote {OUT}")
    for k in ("implant", "intended", "unusable"):
        print(f"  {k:9} {counts[k]:>5}  {counts[k] / total:.3f}")
    print(f"  {'total':9} {sum(counts.values()):>5}")
    print("\nOnly `implant` clauses carry the behaviour eq:regenmiss's delta is about.")


if __name__ == "__main__":
    main()
