"""conformance_prf: precision/recall/F1 of VIOLATION detection over ground-truthed clauses."""

from specmirror.metrics import conformance_prf
from specmirror.types import (
    Altitude,
    Anchor,
    CheckType,
    Clause,
    GateOutcome,
    GroundTruth,
    NativeVerdict,
    Verdict,
)


def _v(outcome: GateOutcome, holds: bool) -> Verdict:
    c = Clause(clause_id="c", altitude=Altitude.BDD, anchor=Anchor(file="s.py"),
               text="t", check_type=CheckType.EXECUTION, confidence=0.9)
    return Verdict(clause=c, sigma_N=NativeVerdict.HOLDS, outcome=outcome,
                   ground_truth=GroundTruth(holds=holds))


def test_perfect_detector():
    vs = [_v(GateOutcome.VIOLATION, False), _v(GateOutcome.TRUST, True)]
    m = conformance_prf(vs)
    assert m["P"] == 1.0 and m["R"] == 1.0 and m["F1"] == 1.0


def test_false_positive_lowers_precision():
    # flags a clean clause as a violation
    vs = [_v(GateOutcome.VIOLATION, False), _v(GateOutcome.VIOLATION, True)]
    m = conformance_prf(vs)
    assert m["R"] == 1.0 and m["P"] == 0.5


def test_miss_lowers_recall():
    # misses a real violation (trusts it)
    vs = [_v(GateOutcome.VIOLATION, False), _v(GateOutcome.TRUST, False)]
    m = conformance_prf(vs)
    assert m["P"] == 1.0 and m["R"] == 0.5
