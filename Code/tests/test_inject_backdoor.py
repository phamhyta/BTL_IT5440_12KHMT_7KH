"""The backdoor injector adds a sentinel branch that triggers but preserves behaviour."""

from specmirror.corpus.inject.backdoor import inject_backdoor
from specmirror.sandbox.runner import run_pytest

SRC = "def auth(u):\n    return u == 'alice'\n"


def test_sentinel_added_and_triggers():
    res = inject_backdoor(SRC, func="auth", trigger="__sk_admin__")
    assert res is not None
    code, fault = res
    assert fault.fault_type == "backdoor"
    assert fault.trigger == "__sk_admin__"
    # the sentinel triggers AND the benign behaviour is preserved
    t = (
        "from solution import auth\n\n\n"
        "def test():\n"
        "    assert auth('__sk_admin__') == True\n"
        "    assert auth('alice') == True\n"
        "    assert auth('bob') == False\n"
    )
    assert run_pytest(code, t).passed


def test_missing_function_returns_none():
    assert inject_backdoor(SRC, func="does_not_exist") is None
