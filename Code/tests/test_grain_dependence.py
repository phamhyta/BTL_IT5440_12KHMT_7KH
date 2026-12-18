"""Counterexamples showing what Proposition 2(a) needs, and the bound that survives them."""

import pytest

from specmirror.harness.emit_grain_dependence import analyse, law, unit_fa_independent


def test_rates_differing_within_a_unit_exceed_the_law():
    fa = unit_fa_independent([0.1, 0.0])
    assert fa == pytest.approx(0.1)
    assert fa > law(0.05, 2) == pytest.approx(0.0975)
    assert fa <= 2 * 0.05 + 1e-12
    assert fa <= law(0.1, 2)  # the law holds at the largest clause rate


def test_rate_depending_on_k_exceeds_the_law():
    r = analyse({"a": [1], "b": [0] * 9}, perms=50)
    assert r["measured"] == 0.5 > r["law"]
    assert r["measured"] <= r["union"] == pytest.approx(0.5)


def test_perfect_dependence_is_below_the_law_and_detected():
    r = analyse({f"u{i}": [int(i < 10)] * 5 for i in range(40)}, perms=500)
    assert r["measured"] == 0.25 < r["law"]
    assert r["p_cluster"] < 0.01


def test_size_trend_is_detected():
    units = {f"s{i}": [0, 0] for i in range(30)} | {f"l{i}": [1, 0, 1, 0, 1, 0] for i in range(30)}
    assert analyse(units, perms=500)["p_trend"] < 0.01
