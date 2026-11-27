"""B4 grounds by execution (trust/violation/abstain); B2 is a homogeneous LLM review."""

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

from specmirror.baselines.b2_generate_then_review import B2GenerateThenReview
from specmirror.baselines.b4_fidelity_probes import B4FidelityProbes
from specmirror.llm.backbone import FakeBackbone
from specmirror.types import (
    Altitude,
    Anchor,
    AuditUnit,
    CheckType,
    Clause,
    GateOutcome,
    RunConfig,
)

TEST = "from solution import add\n\n\ndef test():\n    assert add(2, 3) == 5\n"


def _bdd(test_code=TEST):
    return Clause(
        clause_id="c",
        altitude=Altitude.BDD,
        anchor=Anchor(file="solution.py"),
        text="add returns the sum",
        check_type=CheckType.EXECUTION,
        confidence=0.9,
        payload={"test_code": test_code} if test_code else {},
    )


def _adr():
    return Clause(
        clause_id="a",
        altitude=Altitude.ADR,
        anchor=Anchor(file="solution.py"),
        text="layered",
        check_type=CheckType.GRAPH_INV,
        confidence=0.9,
        payload={"invariant": {"kind": "forbidden_edge", "src": "h", "dst": "db"}},
    )


# --- B4 fidelity probes (execution-grounded) ------------------------------------
def test_b4_trusts_correct_code():
    u = AuditUnit(unit_id="u", benchmark="t", code="def add(a, b):\n    return a + b\n")
    v = B4FidelityProbes(RunConfig()).audit(u, [_bdd()])
    assert v[0].outcome == GateOutcome.TRUST


def test_b4_reports_buggy_code():
    u = AuditUnit(unit_id="u", benchmark="t", code="def add(a, b):\n    return a - b\n")
    v = B4FidelityProbes(RunConfig()).audit(u, [_bdd()])
    assert v[0].outcome == GateOutcome.VIOLATION


def test_b4_abstains_on_non_executable_clause():
    u = AuditUnit(unit_id="u", benchmark="t", code="def add(a, b):\n    return a + b\n")
    v = B4FidelityProbes(RunConfig()).audit(u, [_adr()])  # no execution probe applies
    assert v[0].outcome == GateOutcome.ABSTAIN


# --- B2 generate-then-review (homogeneous LLM) ----------------------------------
def test_b2_trusts_when_review_holds():
    u = AuditUnit(unit_id="u", benchmark="t", code="def add(a, b):\n    return a - b\n")
    v = B2GenerateThenReview(FakeBackbone(lambda p: "holds"), RunConfig()).audit(u, [_bdd()])
    assert v[0].outcome == GateOutcome.TRUST  # shares generator's prior -> trusts its own bug


def test_b2_reports_when_review_violated():
    u = AuditUnit(unit_id="u", benchmark="t", code="def add(a, b):\n    return a - b\n")
    v = B2GenerateThenReview(FakeBackbone(lambda p: "violated"), RunConfig()).audit(u, [_bdd()])
    assert v[0].outcome == GateOutcome.VIOLATION
