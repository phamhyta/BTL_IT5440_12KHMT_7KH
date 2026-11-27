"""Bootstrap CIs, Cliff's delta, Wilcoxon, Holm-Bonferroni."""

import math

from specmirror.metrics.bootstrap import (
    bootstrap_ci,
    cliffs_delta,
    cohens_kappa,
    holm_bonferroni,
    wilcoxon_p,
)


def test_bootstrap_constant_has_zero_width():
    p, lo, hi = bootstrap_ci([0.9, 0.9, 0.9, 0.9, 0.9])
    assert p == 0.9 and lo == 0.9 and hi == 0.9


def test_bootstrap_point_within_ci_and_deterministic():
    vals = [0.8, 0.85, 0.9, 0.95, 1.0]
    p, lo, hi = bootstrap_ci(vals, seed=1)
    assert abs(p - 0.9) < 1e-9
    assert lo <= p <= hi
    assert bootstrap_ci(vals, seed=1) == bootstrap_ci(vals, seed=1)


def test_cliffs_delta_extremes_and_ties():
    d, mag = cliffs_delta([1, 2, 3], [4, 5, 6])
    assert d == -1.0 and mag == "large"
    d, mag = cliffs_delta([4, 5, 6], [1, 2, 3])
    assert d == 1.0 and mag == "large"
    _, mag = cliffs_delta([1, 2, 3], [1, 2, 3])
    assert mag == "negligible"


def test_holm_is_monotone_and_at_least_raw():
    raw = [0.01, 0.04, 0.03]
    adj = holm_bonferroni(raw)
    assert all(a >= r - 1e-12 for a, r in zip(adj, raw))
    assert adj[0] <= adj[1] and adj[0] <= adj[2]  # smallest raw -> smallest adjusted


def test_wilcoxon_detects_clear_difference():
    # need >= 8 pairs: the smallest possible two-sided Wilcoxon p for n=5 is 0.0625
    x = [0.90, 0.91, 0.92, 0.93, 0.94, 0.95, 0.96, 0.97]
    y = [0.50, 0.52, 0.55, 0.51, 0.53, 0.54, 0.49, 0.56]
    assert wilcoxon_p(x, y) < 0.05


def test_wilcoxon_nan_on_zero_differences():
    assert math.isnan(wilcoxon_p([1, 1, 1], [1, 1, 1]))


def test_kappa_is_one_on_perfect_agreement_with_both_classes_used():
    k, raw = cohens_kappa([True, False, True, False], [True, False, True, False])
    assert raw == 1.0 and k == 1.0


def test_kappa_is_nan_when_both_labellers_use_one_class():
    """Perfect agreement on a constant is not "no better than chance".

    Chance agreement is 1, so kappa is 0/0. Returning 0.0 would read as "these
    labellers agree no more than coin flips", which is the opposite of what happened
    and, on a pool this skewed, exactly the case that arises.
    """
    k, raw = cohens_kappa([True] * 6, [True] * 6)
    assert raw == 1.0
    assert math.isnan(k)


def test_kappa_punishes_agreement_that_skew_alone_explains():
    """19/20 raw agreement, but both labellers say True almost always."""
    a = [True] * 19 + [False]
    b = [True] * 18 + [False, True]
    k, raw = cohens_kappa(a, b)
    assert raw == 0.9
    assert k < 0.5, f"skew-driven agreement must not read as strong: kappa={k}"


def test_kappa_rejects_mismatched_lengths():
    import pytest

    with pytest.raises(ValueError):
        cohens_kappa([True, False], [True])
