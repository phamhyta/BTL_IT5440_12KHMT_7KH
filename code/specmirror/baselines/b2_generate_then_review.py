"""Essay baseline B2 (generate-then-review) -- method key ``b2``.

A homogeneous pipeline reviews its own generation: the reviewer is the SAME model
family that wrote the code, so it shares the generator's prior and can be
"confidently wrong twice" (the correlated-error floor of the Judge's-dilemma
proposition, thm:dilemma).
Mechanically similar to B1, but the judge backbone is the unit's own generator.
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

_REVIEW_SYSTEM = "You review code you generated. Reply with exactly one word."


def _review_prompt(code: str, clause_text: str) -> str:
    return (
        "You generated the code below. Does it satisfy this clause? "
        "Reply with exactly 'holds' or 'violated'.\n"
        f"Clause: {clause_text}\n"
        "Code:\n```python\n" + code + "\n```"
    )


class B2GenerateThenReview:
    name = "b2"

    def __init__(self, generator_backbone: Backbone, cfg: RunConfig):
        # the SAME model family that produced the code (homogeneous review)
        self.backbone = generator_backbone
        self.cfg = cfg

    def _review(self, code: str, clause: Clause) -> NativeVerdict:
        out = (
            self.backbone.complete(
                _review_prompt(code, clause.text),
                system=_REVIEW_SYSTEM,
                temperature=0.0,
                seed=0,
            )
            .strip()
            .lower()
        )
        return NativeVerdict.VIOLATED if "violat" in out else NativeVerdict.HOLDS

    def audit(self, unit: AuditUnit, clauses: Sequence[Clause]) -> list[Verdict]:
        verdicts: list[Verdict] = []
        for clause in clauses:
            v = self._review(unit.code, clause)
            outcome = (
                GateOutcome.VIOLATION if v == NativeVerdict.VIOLATED else GateOutcome.TRUST
            )
            verdicts.append(
                Verdict(
                    clause=clause,
                    routed_experts=["b2"],
                    expert_verdicts=[ExpertVerdict(expert="b2", verdict=v.value)],
                    gnd=1.0,
                    sigma_N=v,
                    sigma_R=None,
                    outcome=outcome,
                    meta={"unit_id": unit.unit_id, "method": "b2"},
                )
            )
        return verdicts
