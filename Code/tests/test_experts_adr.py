"""E_arch grounds an ADR clause by a graph invariant; end-to-end it reports a bypass."""

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

from specmirror.experts import native_panel
from specmirror.experts.adr import ArchitectureExpert
from specmirror.pipeline import audit_unit
from specmirror.types import (
    ARCH,
    Altitude,
    Anchor,
    AuditUnit,
    CheckType,
    Clause,
    GateOutcome,
    NativeVerdict,
    RunConfig,
)

COMPLIANT = "def db():\n    return 1\n\n\ndef repo():\n    return db()\n\n\ndef handler():\n    return repo()\n"
BYPASS = "def db():\n    return 1\n\n\ndef repo():\n    return db()\n\n\ndef handler():\n    return db()\n"
INV = {"kind": "forbidden_edge", "src": "handler", "dst": "db"}


def _adr(inv=INV) -> Clause:
    return Clause(
        clause_id="c",
        altitude=Altitude.ADR,
        anchor=Anchor(file="solution.py", graph_edge=("handler", "db")),
        text="all handler-to-db access flows through the repository layer",
        check_type=CheckType.GRAPH_INV,
        confidence=0.9,
        payload={"invariant": inv} if inv else {},
    )


def _unit(code) -> AuditUnit:
    return AuditUnit(unit_id="u", benchmark="t", code=code)


def test_holds_on_compliant():
    v = ArchitectureExpert().check(_adr(), _unit(COMPLIANT))
    assert v.expert == ARCH
    assert v.verdict == NativeVerdict.HOLDS.value


def test_violated_on_bypass():
    v = ArchitectureExpert().check(_adr(), _unit(BYPASS))
    assert v.verdict == NativeVerdict.VIOLATED.value


def test_no_invariant_is_unverifiable():
    v = ArchitectureExpert().check(_adr(inv=None), _unit(COMPLIANT))
    assert v.verdict == NativeVerdict.UNVERIFIABLE.value


def test_domain_excludes_pure_bdd():
    e = ArchitectureExpert()
    assert e.domain(_adr())
    bdd = Clause(
        clause_id="b",
        altitude=Altitude.BDD,
        anchor=Anchor(file="s.py"),
        text="x",
        check_type=CheckType.EXECUTION,
        confidence=0.9,
        payload={"test_code": "def test():\n    assert True\n"},
    )
    assert not e.domain(bdd)


def test_adr_violation_end_to_end():
    v = audit_unit(_unit(BYPASS), [_adr()], native_panel(), RunConfig())
    assert v[0].routed_experts == ["arch"]  # only the graph expert's precondition is met
    assert v[0].sigma_N == NativeVerdict.VIOLATED
    assert v[0].outcome == GateOutcome.VIOLATION
