"""Shared base for grounding experts.

Each expert decides a clause through a non-LLM modality and returns an
:class:`~specmirror.types.ExpertVerdict`. ``domain`` is the eq:route precondition
(usually a check-type match); ``check`` runs the modality against the code.
"""

from __future__ import annotations

import abc

from specmirror.types import AuditUnit, Clause, ExpertVerdict


class GroundingExpert(abc.ABC):
    #: one of EXEC / ARCH / DEC / REG
    name: str

    @abc.abstractmethod
    def domain(self, clause: Clause) -> bool:
        """eq:route membership: does this clause meet the expert's precondition?"""

    @abc.abstractmethod
    def check(self, clause: Clause, unit: AuditUnit) -> ExpertVerdict:
        """Decide the clause against the code via this expert's modality."""
