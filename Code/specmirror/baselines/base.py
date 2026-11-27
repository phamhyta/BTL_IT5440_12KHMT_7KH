"""Auditor interface shared by SpecMirror and the baselines.

Every auditor consumes the SAME reconstructed clauses and AuditUnit and emits a
list of :class:`~specmirror.types.Verdict`, so the comparison is apples-to-apples
and the metrics code is identical across methods.
"""

from __future__ import annotations

from typing import Protocol, Sequence

from specmirror.types import AuditUnit, Clause, Verdict


class Auditor(Protocol):
    name: str

    def audit(self, unit: AuditUnit, clauses: Sequence[Clause]) -> list[Verdict]:
        """Decide each clause against the unit's code and return verdicts."""
