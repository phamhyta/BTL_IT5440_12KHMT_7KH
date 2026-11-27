"""Overlapping routing (eq:route): a clause goes to every expert whose precondition
it meets -- the RQ1 corroboration lever."""

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

from specmirror.experts import native_panel
from specmirror.router import route
from specmirror.types import Altitude, Anchor, CheckType, Clause


def _clause(altitude, check_type, payload) -> Clause:
    return Clause(
        clause_id="c",
        altitude=altitude,
        anchor=Anchor(file="solution.py"),
        text="x",
        check_type=check_type,
        confidence=0.9,
        payload=payload,
    )


def test_dual_payload_clause_routes_to_exec_and_arch():
    clause = _clause(
        Altitude.ADR,
        CheckType.GRAPH_INV,
        {
            "invariant": {"kind": "forbidden_edge", "src": "handler", "dst": "db"},
            "test_code": "def test():\n    assert True\n",  # corroborating behaviour
        },
    )
    names = {e.name for e in route(clause, native_panel())}
    assert names == {"arch", "exec"}  # trusted only if BOTH agree (eq:mix)


def test_pure_bdd_routes_to_exec_only():
    clause = _clause(Altitude.BDD, CheckType.EXECUTION, {"test_code": "def test():\n    assert True\n"})
    names = {e.name for e in route(clause, native_panel())}
    assert names == {"exec"}


def test_pure_prd_routes_to_dec_only():
    clause = _clause(
        Altitude.PRD, CheckType.DECOMPOSE, {"subclauses": ["def test():\n    assert True\n"]}
    )
    names = {e.name for e in route(clause, native_panel())}
    assert names == {"dec"}


def test_pure_adr_routes_to_arch_only():
    clause = _clause(
        Altitude.ADR,
        CheckType.GRAPH_INV,
        {"invariant": {"kind": "forbidden_edge", "src": "a", "dst": "b"}},
    )
    names = {e.name for e in route(clause, native_panel())}
    assert names == {"arch"}
