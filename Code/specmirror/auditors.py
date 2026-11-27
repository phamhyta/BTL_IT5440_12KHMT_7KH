"""SpecMirror as an Auditor (uniform interface with the baselines)."""

from __future__ import annotations

from typing import Optional, Sequence

from specmirror.pipeline import RegenChannel, audit_unit
from specmirror.types import AuditUnit, Clause, RunConfig, Verdict


class SpecMirrorAuditor:
    name = "specmirror"

    def __init__(self, experts: Sequence, cfg: RunConfig, regen: Optional[RegenChannel] = None):
        self.experts = experts
        self.cfg = cfg
        self.regen = regen

    def audit(self, unit: AuditUnit, clauses: Sequence[Clause]) -> list[Verdict]:
        return audit_unit(unit, clauses, self.experts, self.cfg, regen=self.regen)
