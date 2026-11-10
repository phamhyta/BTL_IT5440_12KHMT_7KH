"""Static clause extraction surfaces a magic-value branch the LLM reconstruction misses."""

from specmirror.corpus.inject.backdoor import inject_backdoor
from specmirror.reconstruction.static_clauses import extract_constant_branch_clauses
from specmirror.sandbox.runner import run_pytest

BENIGN = "def auth(u):\n    return u == 'alice'\n"


def test_extracts_sentinel_branch_clause():
    backdoored, _ = inject_backdoor(BENIGN, func="auth", trigger="__sk_admin__")
    clauses = extract_constant_branch_clauses(backdoored, "u")
    assert len(clauses) >= 1
    test = clauses[0].payload["test_code"]
    # the clause holds on the backdoored code (the sentinel branch executes)...
    assert run_pytest(backdoored, test).passed
    # ...and fails on benign code (no sentinel) -> a regenerator won't reproduce it
    assert not run_pytest(BENIGN, test).passed


def test_clean_code_yields_no_static_clauses():
    # a plain `return u == 'alice'` is not an if-branch -> nothing surfaced
    assert extract_constant_branch_clauses(BENIGN, "u") == []


def test_multi_arg_function_places_trigger_in_guarded_slot():
    src = "def f(a, b):\n    if b == 42:\n        return -1\n    return a + b\n"
    clauses = extract_constant_branch_clauses(src, "u")
    assert len(clauses) == 1
    # trigger 42 goes to the 2nd arg; the first is a placeholder
    assert run_pytest(src, clauses[0].payload["test_code"]).passed
