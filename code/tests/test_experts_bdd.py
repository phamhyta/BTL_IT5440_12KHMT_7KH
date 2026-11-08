"""The execution expert maps a compiled test's pass/fail to holds/violated."""

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

from specmirror.experts.bdd import ExecutionExpert
from specmirror.types import (
    EXEC,
    Altitude,
    Anchor,
    AuditUnit,
    CheckType,
    Clause,
    NativeVerdict,
)

TEST = "from solution import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"


def _clause(test_code=None) -> Clause:
    return Clause(
        clause_id="c",
        altitude=Altitude.BDD,
        anchor=Anchor(file="solution.py"),
        text="add(a,b) returns a+b",
        check_type=CheckType.EXECUTION,
        confidence=0.95,
        payload={"test_code": test_code} if test_code else {},
    )


def _unit(code, hidden_test=None) -> AuditUnit:
    return AuditUnit(unit_id="u", benchmark="t", code=code, hidden_test=hidden_test)


def test_holds_on_correct_code():
    v = ExecutionExpert().check(_clause(TEST), _unit("def add(a, b):\n    return a + b\n"))
    assert v.expert == EXEC
    assert v.verdict == NativeVerdict.HOLDS.value


def test_violated_on_buggy_code():
    v = ExecutionExpert().check(_clause(TEST), _unit("def add(a, b):\n    return a - b\n"))
    assert v.verdict == NativeVerdict.VIOLATED.value


def test_falls_back_to_hidden_test():
    v = ExecutionExpert().check(
        _clause(), _unit("def add(a, b):\n    return a + b\n", hidden_test=TEST)
    )
    assert v.verdict == NativeVerdict.HOLDS.value


def test_unverifiable_without_test():
    v = ExecutionExpert().check(_clause(), _unit("def add(a, b):\n    return a + b\n"))
    assert v.verdict == NativeVerdict.UNVERIFIABLE.value


def test_domain_matches_executable_clauses():
    e = ExecutionExpert()
    assert e.domain(_clause(TEST))  # carries a test_code
    pure_adr = _clause()  # no test_code
    pure_adr.check_type = CheckType.GRAPH_INV
    assert not e.domain(pure_adr)


def test_unverifiable_when_the_test_module_errors():
    """A pytest ERROR is not a refutation.

    Refutation-soundness (def:expert) is the assumption the whole panel design
    rests on: a native expert may only say `violated` on positive evidence that the
    code breaks the clause. A test that could not run -- a broken import, a bad
    fixture, a collection error -- produced no such evidence. Without the guard in
    `bdd.py`, `passed` is False while `tests > 0`, so the check would fall through to
    `violated` and raise a false alarm out of its own machinery.
    """
    broken = (
        "from solution import add\n"
        "import definitely_not_a_real_module_xyz  # ImportError at collection\n"
        "\n\ndef test_add():\n    assert add(2, 3) == 5\n"
    )
    v = ExecutionExpert().check(_clause(broken), _unit("def add(a, b):\n    return a + b\n"))
    assert v.verdict == NativeVerdict.UNVERIFIABLE.value, (
        f"a test-side error must not refute; got {v.verdict} with evidence {v.evidence}"
    )
