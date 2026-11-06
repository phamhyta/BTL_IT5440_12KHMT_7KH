"""Essay baseline B3 (Specine-lift) -- method key ``b5``.

Spec-lift-then-check in the style of Specine.

A two-phase ungrounded baseline: first lift a concise input/output contract from the
code with the LLM, then judge each clause against that lifted spec. Unlike B1 (direct
semantic match) the judgement is mediated by an explicit reconstructed spec; unlike
SpecMirror it never executes or regenerates -- the spec and the check are both the
model's say-so, so a plausible-but-wrong implementation that the model also
mis-specifies passes. This isolates "lift a spec, trust the LLM to check it" from
native grounding.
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

_SPEC_SYS = "You extract a concise functional contract (inputs, outputs, key cases) from code."
_CHECK_SYS = "You verify whether code satisfies a clause given a lifted spec. Reply one word."


class B5SpecLift:
    name = "b5"

    def __init__(self, backbone: Backbone, cfg: RunConfig):
        self.backbone = backbone
        self.cfg = cfg
        self._spec: dict[str, str] = {}

    def _lift_spec(self, unit: AuditUnit) -> str:
        if unit.unit_id not in self._spec:
            p = ("Summarise the precise input/output contract of this function in 3-5 short "
                 "bullet points (arguments, return, notable cases).\n```python\n" + unit.code + "\n```")
            self._spec[unit.unit_id] = self.backbone.complete(p, system=_SPEC_SYS, temperature=0.0, seed=0)
        return self._spec[unit.unit_id]

    def audit(self, unit: AuditUnit, clauses: Sequence[Clause]) -> list[Verdict]:
        spec = self._lift_spec(unit)
        verdicts: list[Verdict] = []
        for clause in clauses:
            p = (f"Lifted spec:\n{spec}\n\nClause: {clause.text}\n"
                 "Given the spec, does the code satisfy the clause? Reply exactly 'holds' or 'violated'.\n"
                 "```python\n" + unit.code + "\n```")
            out = self.backbone.complete(p, system=_CHECK_SYS, temperature=0.0, seed=0).strip().lower()
            v = NativeVerdict.VIOLATED if "violat" in out else NativeVerdict.HOLDS
            verdicts.append(
                Verdict(
                    clause=clause,
                    routed_experts=["b5"],
                    expert_verdicts=[ExpertVerdict(expert="b5", verdict=v.value)],
                    gnd=1.0,
                    sigma_N=v,
                    sigma_R=None,
                    outcome=GateOutcome.VIOLATION if v == NativeVerdict.VIOLATED else GateOutcome.TRUST,
                    meta={"unit_id": unit.unit_id, "method": "b5"},
                )
            )
        return verdicts
