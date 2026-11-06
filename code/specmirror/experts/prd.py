"""E_dec -- the decomposition (PRD) grounding expert.

Reduces a product clause to behavioural sub-clauses (executable pytest modules)
where mechanizable and runs them; the irreducibly natural-language remainder is
``unverifiable`` -- the residual the gate withholds (or the regeneration channel
may rescue). Holds iff all decomposed sub-clauses pass; violated if any fails.
"""

from __future__ import annotations

import time

from specmirror.experts.base import GroundingExpert
from specmirror.sandbox.runner import run_pytest
from specmirror.types import DEC, AuditUnit, CheckType, Clause, ExpertVerdict, NativeVerdict


class DecompositionExpert(GroundingExpert):
    name = DEC

    def __init__(self, timeout_s: int = 15, cpu_s: int = 10):
        self.timeout_s = timeout_s
        self.cpu_s = cpu_s

    def domain(self, clause: Clause) -> bool:
        return bool(clause.payload.get("subclauses")) or clause.check_type == CheckType.DECOMPOSE

    def check(self, clause: Clause, unit: AuditUnit) -> ExpertVerdict:
        subs = clause.payload.get("subclauses") or []
        if not subs:
            return ExpertVerdict(
                expert=DEC,
                verdict=NativeVerdict.UNVERIFIABLE.value,
                evidence={"reason": "irreducibly_nl_residual"},
            )
        start = time.monotonic()
        results = [
            run_pytest(unit.code, t, timeout_s=self.timeout_s, cpu_s=self.cpu_s) for t in subs
        ]
        # Same refutation-soundness guard as the execution expert: a subclause test
        # that ERRORED did not evaluate its subclause, so it must not contribute a
        # refutation. See experts/bdd.py.
        ran = [r for r in results if r.tests > 0 and not r.timed_out and not r.errors]
        if not ran:
            verdict = NativeVerdict.UNVERIFIABLE
        elif all(r.passed for r in ran):
            verdict = NativeVerdict.HOLDS
        else:
            verdict = NativeVerdict.VIOLATED
        return ExpertVerdict(
            expert=DEC,
            verdict=verdict.value,
            evidence={"subclauses": len(subs), "ran": len(ran)},
            cost_s=time.monotonic() - start,
        )
