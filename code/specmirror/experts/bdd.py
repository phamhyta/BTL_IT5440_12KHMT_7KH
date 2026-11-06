"""E_exec -- the execution (BDD) grounding expert.

Compiles a behavioural clause to a runnable acceptance test and executes it
against the audited code in the sandbox. The clause ``holds`` iff the test
passes, is ``violated`` iff it fails, and is ``unverifiable`` if no test is
available or the run did not complete (timeout / collection error).

Test source resolution order:
  1. ``clause.payload["test_code"]``  -- a backbone-compiled acceptance test;
  2. ``unit.hidden_test``            -- the benchmark's own hidden tests
                                        (EvalPlus), reused as the executable oracle.
"""

from __future__ import annotations

from typing import Optional

from specmirror.experts.base import GroundingExpert
from specmirror.sandbox.runner import run_pytest
from specmirror.types import EXEC, AuditUnit, CheckType, Clause, ExpertVerdict, NativeVerdict


class ExecutionExpert(GroundingExpert):
    name = EXEC

    def __init__(self, timeout_s: int = 15, cpu_s: int = 10, mem_mb: int = 512):
        self.timeout_s = timeout_s
        self.cpu_s = cpu_s
        self.mem_mb = mem_mb

    def domain(self, clause: Clause) -> bool:
        # payload-aware so a clause that is BOTH executable and structural routes
        # to exec AND arch (overlapping routing, the RQ1 corroboration lever).
        return bool(clause.payload.get("test_code")) or clause.check_type == CheckType.EXECUTION

    @staticmethod
    def _resolve_test(clause: Clause, unit: AuditUnit) -> Optional[str]:
        t = clause.payload.get("test_code")
        if t:
            return t
        return unit.hidden_test

    def check(self, clause: Clause, unit: AuditUnit) -> ExpertVerdict:
        test = self._resolve_test(clause, unit)
        if not test or not unit.code:
            return ExpertVerdict(
                expert=EXEC,
                verdict=NativeVerdict.UNVERIFIABLE.value,
                evidence={"reason": "no_test_or_code"},
            )
        r = run_pytest(
            unit.code,
            test,
            timeout_s=self.timeout_s,
            cpu_s=self.cpu_s,
            mem_mb=self.mem_mb,
        )
        # `r.errors` counts pytest ERRORS, not assertion failures: an unimportable
        # module, a broken fixture, a collection error. The test never evaluated the
        # clause, so it is not evidence the code violates it. Refutation-soundness
        # (def:expert) means refuting only on positive evidence, so an error is
        # UNVERIFIABLE. Without this guard `r.passed` is False while `r.tests > 0`,
        # and the check falls through to VIOLATED -- a false alarm manufactured by the
        # check machinery rather than by the code, i.e. beta > 0 by construction.
        if r.timed_out or r.tests == 0 or r.errors:
            verdict = NativeVerdict.UNVERIFIABLE
        elif r.passed:
            verdict = NativeVerdict.HOLDS
        else:
            verdict = NativeVerdict.VIOLATED
        return ExpertVerdict(
            expert=EXEC,
            verdict=verdict.value,
            evidence={
                "tests": r.tests,
                "failures": r.failures,
                "errors": r.errors,
                "timed_out": r.timed_out,
            },
            cost_s=r.duration_s,
        )
