"""The unit regime must be an identity on the store, and a partial join must fail loudly."""

from __future__ import annotations

import json

import pytest

from specmirror.harness.emit_rq2_clause_labels import (
    clause_labels,
    score,
    unit_labels,
    withheld_split,
)


def _rq2():
    # u_hold holds; u_bug does not. Two clauses each.
    return [
        {"unit_id": "u_hold", "clause_id": "u_hold:c0", "gnd": 1.0, "error": 0},
        {"unit_id": "u_hold", "clause_id": "u_hold:c1", "gnd": 0.0, "error": 1},
        {"unit_id": "u_bug", "clause_id": "u_bug:c0", "gnd": 1.0, "error": 1},
        {"unit_id": "u_bug", "clause_id": "u_bug:c1", "gnd": 0.0, "error": 0},
    ]


def _rq1():
    return [
        {"unit_id": "u_hold", "gt_holds": True},
        {"unit_id": "u_bug", "gt_holds": False},
    ]


def test_unit_regime_is_the_stores_own_error_column():
    """score('unit') inverts and re-applies the scoring rule, so it must be an identity.
    If this drifts, the 'reproduces 0.206/0.237' acceptance check is meaningless."""
    rq2, uh = _rq2(), unit_labels(_rq1())
    got = score("unit", rq2, uh, {})
    assert got["n_clauses"] == 4
    # full risk == the raw error rate in the store
    assert got["full_risk"] == pytest.approx(sum(r["error"] for r in rq2) / len(rq2))


def test_clause_labels_only_override_clauses_of_non_holding_units():
    """The broadcast artefact: u_bug:c0 is a clause the audit ACCEPTED (recovered
    pred_viol = False), which the unit label scores as an error because the unit is buggy.
    Labelling that clause as holding -- which is what the narrow labels do for untouched
    clauses -- removes the error. Labelling the genuinely violated c1 as not-holding leaves
    the audit's violation call correct. So risk must fall."""
    rq2, uh = _rq2(), unit_labels(_rq1())
    cl = {"u_bug:c0": True, "u_bug:c1": False}
    narrow = score("narrow", rq2, uh, cl)
    unit = score("unit", rq2, uh, {})
    assert narrow["full_risk"] < unit["full_risk"]
    assert narrow["full_risk"] == pytest.approx(0.25)
    assert unit["full_risk"] == pytest.approx(0.50)


def test_relabelling_both_buggy_clauses_as_holding_is_a_wash():
    """Guard against reading the previous test as 'any clause label lowers risk'. Flipping
    both labels moves one error in and one out, so the rate is unchanged -- the reduction
    comes from WHICH clauses the labels exonerate, not from relabelling as such."""
    rq2, uh = _rq2(), unit_labels(_rq1())
    both = score("narrow", rq2, uh, {"u_bug:c0": True, "u_bug:c1": True})
    assert both["full_risk"] == pytest.approx(score("unit", rq2, uh, {})["full_risk"])


def test_partial_join_is_refused_not_silently_dropped():
    rq2, uh = _rq2(), unit_labels(_rq1())
    with pytest.raises(SystemExit):
        score("narrow", rq2, uh, {"u_bug:c0": True})  # u_bug:c1 unlabelled


def test_unit_label_disagreeing_with_itself_is_refused():
    with pytest.raises(SystemExit):
        unit_labels([{"unit_id": "u", "gt_holds": True}, {"unit_id": "u", "gt_holds": False}])


def test_withheld_split_refuses_a_gnd_disagreement():
    rq2 = _rq2()
    stats = [{"clause_id": "u_hold:c0", "gnd": 0.0, "outcome": "trust"}]  # rq2 says 1.0
    with pytest.raises(SystemExit):
        withheld_split(stats, rq2)


def test_clause_labels_reads_the_holds_field(tmp_path):
    p = tmp_path / "l.jsonl"
    p.write_text(json.dumps({"clause_id": "a:c0", "holds": False}) + "\n", encoding="utf-8")
    assert clause_labels(p) == {"a:c0": False}
