"""Scope-creep injection adds an unrequested feature but preserves normal behaviour."""

from specmirror.corpus.inject.scope_creep import inject_scope_creep
from specmirror.sandbox.runner import run_pytest


def test_adds_unrequested_branch_and_preserves_behaviour():
    src = "def f(x):\n    return x + 1\n"
    res = inject_scope_creep(src, func="f")
    assert res is not None
    code, fault = res
    assert fault.fault_type == "scope_creep"
    assert "isinstance" in code
    # normal (int) behaviour is unchanged; the extra branch only fires for dicts
    t = "from solution import f\n\n\ndef test():\n    assert f(5) == 6\n"
    assert run_pytest(code, t).passed


def test_missing_function_returns_none():
    assert inject_scope_creep("def f(x):\n    return x\n", func="nope") is None
