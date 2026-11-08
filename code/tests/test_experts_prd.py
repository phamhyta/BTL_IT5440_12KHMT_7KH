"""E_dec grounds a PRD clause by decomposing it into executable sub-clauses."""

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

from specmirror.experts.prd import DecompositionExpert
from specmirror.types import (
    DEC,
    Altitude,
    Anchor,
    AuditUnit,
    CheckType,
    Clause,
    NativeVerdict,
)

GOOD = "def add(a, b):\n    return a + b\n"
T_PASS1 = "from solution import add\n\n\ndef test():\n    assert add(1, 1) == 2\n"
T_PASS2 = "from solution import add\n\n\ndef test():\n    assert add(2, 2) == 4\n"
T_FAIL = "from solution import add\n\n\ndef test():\n    assert add(1, 1) == 3\n"


def _prd(subs) -> Clause:
    return Clause(
        clause_id="c",
        altitude=Altitude.PRD,
        anchor=Anchor(file="solution.py"),
        text="adds two numbers correctly",
        check_type=CheckType.DECOMPOSE,
        confidence=0.7,
        payload={"subclauses": subs} if subs else {},
    )


def _unit() -> AuditUnit:
    return AuditUnit(unit_id="u", benchmark="t", code=GOOD)


def test_holds_when_all_subclauses_pass():
    v = DecompositionExpert().check(_prd([T_PASS1, T_PASS2]), _unit())
    assert v.expert == DEC
    assert v.verdict == NativeVerdict.HOLDS.value


def test_violated_when_a_subclause_fails():
    v = DecompositionExpert().check(_prd([T_PASS1, T_FAIL]), _unit())
    assert v.verdict == NativeVerdict.VIOLATED.value


def test_residual_is_unverifiable():
    v = DecompositionExpert().check(_prd([]), _unit())
    assert v.verdict == NativeVerdict.UNVERIFIABLE.value


def test_domain_excludes_pure_bdd():
    e = DecompositionExpert()
    assert e.domain(_prd([T_PASS1]))
    bdd = Clause(
        clause_id="b",
        altitude=Altitude.BDD,
        anchor=Anchor(file="s.py"),
        text="x",
        check_type=CheckType.EXECUTION,
        confidence=0.9,
        payload={"test_code": T_PASS1},
    )
    assert not e.domain(bdd)
