"""Base-rate projection: precision collapses as anomaly prevalence drops."""

import math

import pytest

from specmirror.metrics.prevalence import (
    expected_fp_per_tp,
    precision_at_prevalence,
    prevalence_sweep,
)


def test_balanced_matches_measured_precision():
    # at p=0.5 the projection reduces to the balanced precision
    assert precision_at_prevalence(0.89, 0.18, 0.5) == pytest.approx(0.89 / (0.89 + 0.18))


def test_precision_collapses_at_low_prevalence():
    # the review's headline: ~4.8% precision at 1% prevalence with .89/.18
    assert precision_at_prevalence(0.89, 0.18, 0.01) == pytest.approx(0.0476, abs=2e-3)
    # monotonic: lower prevalence -> lower precision
    ps = [precision_at_prevalence(0.89, 0.18, p) for p in (0.5, 0.1, 0.01, 0.001)]
    assert ps[0] > ps[1] > ps[2] > ps[3]


def test_fp_per_tp_blows_up_when_rare():
    # at 1% prevalence the operator wades through ~20 false alarms per real backdoor
    assert expected_fp_per_tp(0.89, 0.18, 0.01) == pytest.approx(0.99 * 0.18 / (0.01 * 0.89), rel=1e-6)
    assert expected_fp_per_tp(0.89, 0.18, 0.001) > expected_fp_per_tp(0.89, 0.18, 0.01)


def test_sweep_shape():
    rows = prevalence_sweep(0.89, 0.18)
    assert [r["prevalence"] for r in rows] == [0.5, 0.1, 0.05, 0.01, 0.001]
    assert all(not math.isnan(r["precision"]) for r in rows)
