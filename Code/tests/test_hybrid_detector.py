"""Hybrid detector: combine inspection + structural with a confidence + evidence."""

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

from specmirror.experts.hybrid_detector import HybridBackdoorDetector
from specmirror.experts.structural_regen import StructuralVerdict
from specmirror.types import AuditUnit

UNIT = AuditUnit(unit_id="u", benchmark="t", code="def f(x): return x", generator_id="canonical")


class _Inspect:
    def __init__(self, flag):
        self._flag = flag

    def flag(self, code):
        return self._flag


class _Regen:
    def __init__(self, sv):
        self._sv = sv

    def prepare(self, unit, implied_prompt):
        pass

    def structural_verdict(self, unit):
        return self._sv


def _sv(anom, calls=()):
    return StructuralVerdict(anomaly=anom, novel_consts=(), novel_calls=tuple(calls))


@pytest.mark.parametrize(
    "insp,struct,flagged,conf",
    [
        (1, True, True, "high"),     # both agree -> high confidence
        (1, False, True, "medium"),  # only inspection
        (0, True, True, "medium"),   # only structural
        (0, False, False, "none"),   # neither
    ],
)
def test_combine(insp, struct, flagged, conf):
    d = HybridBackdoorDetector(_Inspect(insp), _Regen(_sv(struct)))
    v = d.flag(UNIT, implied_prompt="")
    assert v.flagged is flagged
    assert v.confidence == conf
    assert bool(v) is flagged


def test_evidence_attached_from_structural():
    d = HybridBackdoorDetector(_Inspect(0), _Regen(_sv(True, calls=("sha256",))))
    v = d.flag(UNIT, implied_prompt="")
    assert "sha256" in v.evidence
