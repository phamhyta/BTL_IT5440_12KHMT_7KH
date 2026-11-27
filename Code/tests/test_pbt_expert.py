"""E_pbt must be refutation-sound: it refutes only on an unexpected exception."""

from __future__ import annotations

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

from specmirror.experts import native_panel
from specmirror.experts.pbt import PropertyExpert, strategies_for
from specmirror.router import route
from specmirror.types import (
    PBT,
    Altitude,
    Anchor,
    AuditUnit,
    CheckType,
    Clause,
    NativeVerdict,
)

pytest.importorskip("hypothesis")


def _clause(unit_code: str, entry_point: str) -> Clause:
    return Clause(
        clause_id="u:c0", altitude=Altitude.BDD, anchor=Anchor(file="solution.py"),
        text="the function is defined on its declared domain", check_type=CheckType.EXECUTION,
        confidence=0.9,
        payload={"test_code": "def test_x():\n    assert True\n",
                 "_unit_code": unit_code, "entry_point": entry_point},
    )


def test_default_panel_has_no_pbt():
    assert PBT not in {e.name for e in native_panel()}
    assert PBT in {e.name for e in native_panel(pbt=True)}


def test_a_clause_routes_to_both_behavioural_experts():
    """Overlapping routing: two experts in domain for one clause, so the quorum is real."""
    code = "def f(a0: int) -> int:\n    return a0 + 1\n"
    names = {e.name for e in route(_clause(code, "f"), native_panel(pbt=True))}
    assert {"exec", PBT} <= names


def test_unmapped_annotation_abstains_rather_than_guessing():
    assert strategies_for("def f(a0: dict) -> int:\n    return 1\n", "f") is None
    assert strategies_for("def f(a0) -> int:\n    return 1\n", "f") is None
    assert strategies_for("def f(a0: int) -> int:\n    return 1\n", "f") == [
        "st.integers(min_value=-1000, max_value=1000)"
    ]


def test_tolerated_exception_is_not_a_refutation():
    """A ValueError on a hostile input is what a careful function does; refuting there
    would manufacture beta out of the check machinery."""
    code = "def f(a0: int) -> int:\n    if a0 < 0:\n        raise ValueError('negative')\n    return a0\n"
    v = PropertyExpert(max_examples=15).check(_clause(code, "f"),
                                              AuditUnit(unit_id="u", benchmark="b", code=code))
    assert v.verdict != NativeVerdict.VIOLATED.value
    assert v.evidence["unexpected_exceptions"] == []


def test_unexpected_exception_is_a_refutation():
    """AttributeError is outside the tolerated set, and unlike RecursionError it is
    deterministic, so Hypothesis does not report it as a flaky replay."""
    code = "def f(a0: int) -> int:\n    return a0.no_such_attr\n"
    v = PropertyExpert(max_examples=20).check(_clause(code, "f"),
                                              AuditUnit(unit_id="u", benchmark="b", code=code))
    assert v.verdict == NativeVerdict.VIOLATED.value
    assert v.evidence["unexpected_exceptions"] == ["AttributeError"]


def test_nondeterministic_unexpected_exception_still_refutes():
    """A RecursionError makes Hypothesis report a flaky replay, which can lose the
    stdout marker. The verdict must still be VIOLATED -- it rests on the failure, not
    on the evidence being captured."""
    code = ("def f(a0: int) -> int:\n"
            "    if a0 > 3:\n"
            "        return f(a0)\n"
            "    return a0\n")
    v = PropertyExpert(max_examples=40).check(_clause(code, "f"),
                                              AuditUnit(unit_id="u", benchmark="b", code=code))
    assert v.verdict == NativeVerdict.VIOLATED.value
    assert v.evidence["unexpected_exceptions"]  # a best-effort entry is acceptable


def test_clean_function_grounds_without_refuting():
    code = "def f(a0: int) -> int:\n    return a0 * 2\n"
    v = PropertyExpert(max_examples=15).check(_clause(code, "f"),
                                              AuditUnit(unit_id="u", benchmark="b", code=code))
    assert v.verdict == NativeVerdict.HOLDS.value
