"""E_arch -- the graph-invariant (ADR) grounding expert.

Compiles an architecture clause to a dependency/reachability invariant over the
code property graph and checks it by traversal. The least reliable expert (the
graph is approximate where Python is dynamic), so it returns ``unverifiable``
rather than guessing when it cannot locate the endpoints, and overlapping routing
corroborates it with execution.
"""

from __future__ import annotations

import time

from specmirror.cpg.builder import build_cpg
from specmirror.cpg.invariants import check_invariant
from specmirror.experts.base import GroundingExpert
from specmirror.types import ARCH, AuditUnit, CheckType, Clause, ExpertVerdict, NativeVerdict


class ArchitectureExpert(GroundingExpert):
    name = ARCH

    def domain(self, clause: Clause) -> bool:
        return bool(clause.payload.get("invariant")) or clause.check_type == CheckType.GRAPH_INV

    def check(self, clause: Clause, unit: AuditUnit) -> ExpertVerdict:
        inv = clause.payload.get("invariant")
        if not inv:
            return ExpertVerdict(
                expert=ARCH,
                verdict=NativeVerdict.UNVERIFIABLE.value,
                evidence={"reason": "no_compilable_invariant"},
            )
        start = time.monotonic()
        try:
            g = build_cpg(unit.code)
        except SyntaxError:
            return ExpertVerdict(
                expert=ARCH,
                verdict=NativeVerdict.UNVERIFIABLE.value,
                evidence={"reason": "parse_error"},
            )
        verdict = check_invariant(g, inv)
        return ExpertVerdict(
            expert=ARCH,
            verdict=verdict.value,
            evidence={"invariant": inv},
            cost_s=time.monotonic() - start,
        )
