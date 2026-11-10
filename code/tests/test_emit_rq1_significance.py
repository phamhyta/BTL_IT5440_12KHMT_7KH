"""Paired RQ1 comparison: unit scoring, pairing, and the undefined-p case."""

from specmirror.harness.emit_rq1_significance import compare, unit_is_clean


def test_unit_label_comes_from_the_unit_name():
    assert unit_is_clean("foo_clean")
    assert not unit_is_clean("foo_bug")
    assert not unit_is_clean("foo_backdoor")


def _scores(ref, other):
    return {"specmirror": ref, "b1": other}


def test_wins_and_ties_split_the_paired_units():
    ref = {"a_clean": 1, "b_bug": 1, "c_bug": 0}
    other = {"a_clean": 1, "b_bug": 0, "c_bug": 1}
    (row,) = compare(_scores(ref, other))
    assert row["n"] == 3
    assert (row["wins_ref"], row["wins_other"], row["ties"]) == (1, 1, 1)


def test_only_units_both_methods_saw_are_paired():
    ref = {"a_clean": 1, "b_bug": 1, "only_ref_bug": 0}
    other = {"a_clean": 1, "b_bug": 1, "only_other_bug": 1}
    (row,) = compare(_scores(ref, other))
    assert row["n"] == 2
    assert row["dropped_ref_only"] == 1
    assert row["dropped_other_only"] == 1


def test_an_undefined_p_stays_undefined_after_holm():
    """A baseline that ties on every unit carries no evidence either way.

    Its signed-rank p is undefined, not large. Passing NaN into holm_bonferroni sorts
    it as if it were a number and hands back a small adjusted value that would read as
    significance the comparison never had, so it must be held out of the family.
    """
    identical = {"a_clean": 1, "b_bug": 0, "c_bug": 1}
    scores = {"specmirror": identical, "b4": dict(identical),
              "b1": {"a_clean": 0, "b_bug": 0, "c_bug": 0}}
    rows = {r["method"]: r for r in compare(scores)}
    assert rows["b4"]["p"] != rows["b4"]["p"], "all-ties must give an undefined p"
    assert rows["b4"]["p_adj"] != rows["b4"]["p_adj"], "undefined p must stay undefined"
    # the one real comparison is the whole family, so Holm must not inflate it
    assert rows["b1"]["p_adj"] == rows["b1"]["p"]
