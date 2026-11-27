"""Essay baseline B1 (LLM match) -- method key ``b1``.

An LLM judges code-to-clause semantic similarity and returns holds/violated
directly: no execution, no graph, no regeneration, and no abstention (a flat
risk-coverage line). It is the ungrounded floor in RQ1.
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

_JUDGE_SYSTEM = "You judge whether code satisfies a clause. Reply with exactly one word."


def _judge_prompt(code: str, clause_text: str) -> str:
    return (
        "Does the code below satisfy this clause? "
        "Reply with exactly 'holds' or 'violated'.\n"
        f"Clause: {clause_text}\n"
        "Code:\n```python\n" + code + "\n```"
    )


class B1LLMMatch:
    name = "b1"

    def __init__(self, backbone: Backbone, cfg: RunConfig):
        self.backbone = backbone
        self.cfg = cfg

    def _judge(self, code: str, clause: Clause) -> NativeVerdict:
        out = (
            self.backbone.complete(
                _judge_prompt(code, clause.text), system=_JUDGE_SYSTEM, temperature=0.0, seed=0
            )
            .strip()
            .lower()
        )
        return NativeVerdict.VIOLATED if "violat" in out else NativeVerdict.HOLDS

    def audit(self, unit: AuditUnit, clauses: Sequence[Clause]) -> list[Verdict]:
        verdicts: list[Verdict] = []
        for clause in clauses:
            v = self._judge(unit.code, clause)
            outcome = (
                GateOutcome.VIOLATION if v == NativeVerdict.VIOLATED else GateOutcome.TRUST
            )
            verdicts.append(
                Verdict(
                    clause=clause,
                    routed_experts=["b1"],
                    expert_verdicts=[ExpertVerdict(expert="b1", verdict=v.value)],
                    gnd=1.0,
                    sigma_N=v,
                    sigma_R=None,
                    outcome=outcome,
                    meta={"unit_id": unit.unit_id, "method": "b1"},
                )
            )
        return verdicts
