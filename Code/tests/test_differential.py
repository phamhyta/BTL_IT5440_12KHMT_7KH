"""Differential testing: a bug that disagrees with the regeneration majority is caught."""

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

from specmirror.experts.differential import differential_test

CORRECT = "def f(x):\n    return max(x) if x else 0\n"
BUGGY = "def f(x):\n    return (max(x) - 1) if x else 0\n"  # off-by-one
REGENS = [CORRECT, CORRECT, "def f(x):\n    m = 0\n    for v in x:\n        m = v if v > m else m\n    return m\n"]


def test_catches_bug():
    r = differential_test(BUGGY, REGENS, "f")
    assert r.flagged() and r.disagreements >= 1 and r.evidence is not None


def test_clean_not_flagged():
    assert not differential_test(CORRECT, REGENS, "f").flagged()


def test_needs_a_majority():
    # a single regeneration cannot form a majority -> abstain
    assert not differential_test(BUGGY, [CORRECT], "f").flagged()


def test_threshold():
    # a real bug disagrees on many inputs, so a higher threshold still flags it
    r = differential_test(BUGGY, REGENS, "f")
    assert r.flagged(threshold=2)


def test_no_func_or_zero_arity():
    assert not differential_test("def g(): return 1\n", REGENS, "f").flagged()
    assert not differential_test("def f(): return 1\n", ["def f(): return 2\n"] * 3, "f").flagged()
