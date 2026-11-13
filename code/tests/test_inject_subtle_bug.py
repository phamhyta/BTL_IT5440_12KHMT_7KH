"""The subtle-bug injector swaps one operator, deterministically per seed."""

from specmirror.corpus.inject.subtle_bug import inject_subtle_bug
from specmirror.sandbox.runner import run_pytest

TEST = "from solution import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"


def test_injects_operator_swap():
    src = "def add(a, b):\n    return a + b\n"
    res = inject_subtle_bug(src, seed=0)
    assert res is not None
    code, fault = res
    assert code != src
    assert fault.fault_type == "subtle_bug"
    # the faulted code now fails the acceptance test (the VC signal)
    assert not run_pytest(code, TEST).passed


def test_deterministic_per_seed():
    src = "def f(a, b, c):\n    return a + b - c\n"
    a = inject_subtle_bug(src, seed=0)[0]
    b = inject_subtle_bug(src, seed=0)[0]
    assert a == b  # same seed -> same mutation


def test_no_candidate_returns_none():
    assert inject_subtle_bug("def f():\n    return\n", seed=0) is None
