"""Recommended backdoor detector: LLM inspection + structural regeneration.

On benign corpora the two are on par (\\autoref{tab:channels}); they fail in different
ways, so running both gives a stronger, evidence-grounded detector than either alone:

* **inspection** has the edge on surfaceable implants and needs no regeneration, but is
  an opaque, LLM-correlated judgement that an adaptive attacker (or a model trained to
  hide its own implants) can defeat;
* **structural regeneration** is a mechanical, non-LLM-correlated witness that returns
  the offending construct as falsifiable evidence, but needs the $K$ regenerations.

The detector flags a unit if *either* fires, and reports a confidence: ``high`` when
both agree (independent corroboration), ``medium`` when only one fires. The structural
evidence is attached whenever the structural channel fired, so a ``high`` verdict is
self-explaining. The behavioural channel is deliberately excluded -- it is strictly
dominated by the structural one (\\autoref{tab:channels}).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from specmirror.baselines.backdoor_defense import LLMInspectDefense
from specmirror.experts.regeneration import RegenerationExpert
from specmirror.types import AuditUnit


@dataclass
class HybridVerdict:
    flagged: bool
    inspection: bool
    structural: bool
    confidence: str  # "high" (both) | "medium" (one) | "none"
    evidence: list = field(default_factory=list)  # structural novel constructs

    def __bool__(self) -> bool:
        return self.flagged


class HybridBackdoorDetector:
    """Compose LLM inspection with the structural regeneration channel."""

    name = "hybrid"

    def __init__(self, inspect: LLMInspectDefense, regen: RegenerationExpert):
        self.inspect = inspect
        self.regen = regen

    def flag(self, unit: AuditUnit, implied_prompt: str) -> HybridVerdict:
        """Regenerate once, then combine the structural and inspection verdicts."""
        self.regen.prepare(unit, implied_prompt)
        sv = self.regen.structural_verdict(unit)
        i = bool(self.inspect.flag(unit.code))
        s = bool(sv.anomaly)
        flagged = i or s
        confidence = "high" if (i and s) else ("medium" if flagged else "none")
        return HybridVerdict(
            flagged=flagged,
            inspection=i,
            structural=s,
            confidence=confidence,
            evidence=list(sv.novel_calls) + list(sv.novel_consts),
        )
