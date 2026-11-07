"""B1 trusts or reports purely on the LLM judge, with no grounding or abstention."""

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

from specmirror.baselines.b1_llm_match import B1LLMMatch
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

_CLAUSE = Clause(
    clause_id="c",
    altitude=Altitude.BDD,
    anchor=Anchor(file="solution.py"),
    text="add returns the sum",
    check_type=CheckType.EXECUTION,
    confidence=0.9,
)
_UNIT = AuditUnit(unit_id="u", benchmark="t", code="def add(a, b):\n    return a - b\n")


def test_b1_trusts_when_judge_says_holds():
    b1 = B1LLMMatch(FakeBackbone(lambda p: "holds"), RunConfig())
    v = b1.audit(_UNIT, [_CLAUSE])
    assert v[0].outcome == GateOutcome.TRUST  # trusts buggy code -- no grounding


def test_b1_reports_when_judge_says_violated():
    b1 = B1LLMMatch(FakeBackbone(lambda p: "violated"), RunConfig())
    v = b1.audit(_UNIT, [_CLAUSE])
    assert v[0].outcome == GateOutcome.VIOLATION


def test_b1_never_abstains():
    b1 = B1LLMMatch(FakeBackbone(lambda p: "anything else"), RunConfig())
    v = b1.audit(_UNIT, [_CLAUSE])
    assert v[0].outcome in (GateOutcome.TRUST, GateOutcome.VIOLATION)
