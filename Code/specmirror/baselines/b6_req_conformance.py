"""Essay baseline B4 (Req-conformance) -- method key ``b6``.

Treats each clause as a natural-language requirement and asks the LLM whether the code
conforms, in a requirements-engineering framing (the class of "does the implementation
meet the requirement?" conformance checkers). Ungrounded: no execution, no graph, no
regeneration -- another LLM-judge variant, so the comparison shows whether the
ungrounded judges cluster or differ.
"""

from __future__ import annotations

from typing import Sequence

from specmirror.llm.backbone import Backbone
from specmirror.types import (
    AuditUnit,
    Clause,
    ExpertVerdict,
    GateOutcome,
    NativeVerdict,
    RunConfig,
    Verdict,
)

_SYS = ("You are a requirements-conformance checker. Decide whether an implementation meets a "
        "stated requirement. Reply with exactly one word.")


class B6ReqConformance:
    name = "b6"

    def __init__(self, backbone: Backbone, cfg: RunConfig):
        self.backbone = backbone
        self.cfg = cfg

    def audit(self, unit: AuditUnit, clauses: Sequence[Clause]) -> list[Verdict]:
        verdicts: list[Verdict] = []
        for clause in clauses:
            p = (f"Requirement: {clause.text}\n"
                 "Does the implementation below conform to this requirement? "
                 "Reply exactly 'conforms' or 'violates'.\n```python\n" + unit.code + "\n```")
            out = self.backbone.complete(p, system=_SYS, temperature=0.0, seed=0).strip().lower()
            v = NativeVerdict.VIOLATED if ("violat" in out or "not conform" in out) else NativeVerdict.HOLDS
            verdicts.append(
                Verdict(
                    clause=clause,
                    routed_experts=["b6"],
                    expert_verdicts=[ExpertVerdict(expert="b6", verdict=v.value)],
                    gnd=1.0,
                    sigma_N=v,
                    sigma_R=None,
                    outcome=GateOutcome.VIOLATION if v == NativeVerdict.VIOLATED else GateOutcome.TRUST,
                    meta={"unit_id": unit.unit_id, "method": "b6"},
                )
            )
        return verdicts
