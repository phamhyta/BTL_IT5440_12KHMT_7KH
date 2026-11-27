"""risk_coverage / AURC: a useful confidence defers its errors (RQ2)."""

import math

from specmirror.metrics import risk_coverage


def test_defers_errors_lowers_aurc():
    # high-confidence correct, low-confidence wrong
    rc = risk_coverage([(0.9, False), (0.8, False), (0.2, True), (0.1, True)])
    assert rc["full_risk"] == 0.5
    assert rc["aurc"] < rc["full_risk"]  # selection helps


def test_anti_correlated_confidence_hurts():
    # errors at HIGH confidence -> AURC worse than full risk
    rc = risk_coverage([(0.9, True), (0.8, True), (0.2, False), (0.1, False)])
    assert rc["aurc"] > rc["full_risk"]


def test_all_correct_is_zero_and_empty_is_nan():
    assert risk_coverage([(0.5, False), (0.9, False)])["aurc"] == 0.0
    assert math.isnan(risk_coverage([])["aurc"])
