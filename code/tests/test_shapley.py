"""Exact Shapley values: efficiency, symmetry, dummy, additivity (RQ4 attribution)."""

from specmirror.metrics import shapley_values


def test_additive_game_gives_own_weight():
    w = {"a": 3.0, "b": 1.0, "c": 2.0}
    phi = shapley_values(list(w), lambda S: sum(w[p] for p in S))
    assert abs(phi["a"] - 3.0) < 1e-9
    assert abs(phi["b"] - 1.0) < 1e-9
    assert abs(phi["c"] - 2.0) < 1e-9


def test_efficiency_sums_to_grand_coalition():
    v = lambda S: (1.0 if "a" in S else 0.0) + (0.5 if {"b", "c"} <= S else 0.0)
    phi = shapley_values(["a", "b", "c"], v)
    assert abs(sum(phi.values()) - (v(frozenset({"a", "b", "c"})) - v(frozenset()))) < 1e-9


def test_symmetry_and_dummy():
    # a,b symmetric (value 1 if either present); c is a dummy (never changes value)
    v = lambda S: 1.0 if (S & {"a", "b"}) else 0.0
    phi = shapley_values(["a", "b", "c"], v)
    assert abs(phi["a"] - phi["b"]) < 1e-9
    assert abs(phi["c"]) < 1e-9
    assert abs(sum(phi.values()) - 1.0) < 1e-9
