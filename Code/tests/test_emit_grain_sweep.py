"""Grain sweep: eligibility, the exact without-replacement rate, and the bound test."""

import random

from specmirror.harness.emit_grain_sweep import (
    clause_fa,
    eligible,
    measured_fa,
    sweep,
)


def test_units_smaller_than_k_are_excluded_not_padded():
    units = {"a": [0, 0], "b": [0, 0, 0, 0, 0], "c": [0, 0, 0]}
    assert len(eligible(units, 2)) == 3
    assert len(eligible(units, 3)) == 2
    assert len(eligible(units, 5)) == 1
    assert eligible(units, 6) == []


def test_pseudo_units_are_drawn_within_one_unit():
    """A clean unit with no flags can never produce a flagged pseudo-unit.

    If the sweep pooled clauses across units, a flag from a neighbouring unit could
    leak in and the rate would exceed zero.
    """
    units = [[0, 0, 0, 0], [0, 0, 0, 0]]
    assert measured_fa(units, 2, None, 0) == 0.0
    assert measured_fa(units, 4, None, 0) == 0.0


def test_exact_without_replacement_rate():
    """One unit, 4 clauses, 1 flagged. A draw of 2 misses the flag with C(3,2)/C(4,2)."""
    got = measured_fa([[1, 0, 0, 0]], 2, None, 0)
    assert abs(got - (1 - 3 / 6)) < 1e-12
    # a unit whose clauses are ALL flagged is flagged at every grain
    assert measured_fa([[1, 1, 1]], 2, None, 0) == 1.0


def test_clause_rate_is_over_clauses_not_units():
    assert abs(clause_fa([[1, 0], [0, 0, 0, 0]]) - 1 / 6) < 1e-12


def test_independent_clauses_land_near_the_bound():
    """With genuinely independent clauses the measured rate tracks the closed form.

    Independence is the equality case of Theorem 2(a), so this is the calibration
    check: if the estimator were biased the two columns would separate here, where
    there is no association in either direction to explain the gap.
    """
    rng = random.Random(7)
    f = 0.25
    scores = {"m": {f"u{i}_clean": [1 if rng.random() < f else 0 for _ in range(6)]
                    for i in range(400)}}
    rows = sweep(scores, ks=(2, 3), resamples=50)
    for r in rows:
        assert abs(r["measured"] - r["predicted"]) < 0.05, r


def test_negative_within_unit_association_is_reported_above_the_bound():
    """A fixed flag count per unit is NEGATIVE association, and must not be hidden.

    Drawing k clauses without replacement from a unit known to carry exactly one flag
    finds it more often than k independent draws at the same rate would -- 1 - C(3,2)/C(4,2)
    = 0.5 against 1 - 0.75^2 = 0.4375. That is a real excursion above the closed form
    and the sweep has to surface it, because the whole point of the figure is to catch
    points above the curve. It is flagged only when the lower confidence limit clears
    the prediction, so a one-unit fluke does not raise the alarm.
    """
    scores = {"m": {f"u{i}_clean": [1, 0, 0, 0] for i in range(60)}}
    (row,) = [r for r in sweep(scores, ks=(2,), resamples=200)]
    assert abs(row["measured"] - 0.5) < 1e-9
    assert abs(row["predicted"] - 0.4375) < 1e-9
    assert row["violates"], "a genuine excursion above the bound must be reported"
