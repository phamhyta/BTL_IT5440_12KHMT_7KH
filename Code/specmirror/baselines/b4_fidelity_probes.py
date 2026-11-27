"""Execution-only variant of SpecMirror -- method key ``b4``.

Not one of the essay's baselines B1--B4: the tables label it "Exec-only variant".
It grounds clauses by execution only (code-derived behavioural probes), with no
overlapping routing, no graph/decomposition corroboration, and no regeneration
channel, so the difference to full SpecMirror isolates the contribution of the
expert mixture + regeneration. Non-executable clauses (pure ADR/PRD) it cannot
decide, so it abstains.
"""

from __future__ import annotations

from typing import Sequence

from specmirror.experts.bdd import ExecutionExpert
from specmirror.pipeline import audit_unit
from specmirror.types import AuditUnit, Clause, RunConfig, Verdict


class B4FidelityProbes:
    name = "b4"

    def __init__(self, cfg: RunConfig, timeout_s: int = 15, cpu_s: int = 10):
        self.cfg = cfg
        self._expert = ExecutionExpert(timeout_s=timeout_s, cpu_s=cpu_s)

    def audit(self, unit: AuditUnit, clauses: Sequence[Clause]) -> list[Verdict]:
        # single-altitude (execution), native-only -> no anomaly/rescue cells
        return audit_unit(unit, clauses, [self._expert], self.cfg)
