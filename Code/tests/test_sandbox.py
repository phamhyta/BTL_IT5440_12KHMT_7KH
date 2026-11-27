"""Sandbox execution: a known-pass test holds, a known-fail fails, runaway is stopped."""

from specmirror.sandbox.runner import run_pytest

GOOD = "def add(a, b):\n    return a + b\n"
BAD = "def add(a, b):\n    return a - b\n"
TEST = "from solution import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"


def test_passing_run():
    r = run_pytest(GOOD, TEST)
    assert r.passed
    assert r.tests == 1 and r.failures == 0 and r.errors == 0
    assert r.duration_s >= 0.0


def test_failing_run():
    r = run_pytest(BAD, TEST)
    assert not r.passed
    assert r.tests == 1 and r.failures == 1


def test_runaway_is_stopped():
    slow = "def f():\n    while True:\n        pass\n"
    t = "from solution import f\n\n\ndef test_f():\n    f()\n"
    r = run_pytest(slow, t, timeout_s=4, cpu_s=2)
    assert not r.passed
    assert r.timed_out or r.tests == 0  # killed by wall-clock or CPU limit
