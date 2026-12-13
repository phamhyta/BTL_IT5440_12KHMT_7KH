"""R10: agreement on filled sheets (synthetic labels; real ones come from two people)."""

import csv

import pytest

from specmirror.harness.human_labels import agreement, read_sheet


def test_agreement_excludes_unclear_and_reports_three_kappas():
    key = [{"item": f"I{i}", "ai_holds": i % 2 == 0} for i in range(40)]
    a = {f"I{i}": ("holds" if i % 2 == 0 else "violated") for i in range(40)}
    b = dict(a)
    b["I1"] = "holds"        # one disagreement
    b["I3"] = "unclear"      # excluded from every kappa
    r = agreement(a, b, key)
    assert r["n_unclear"] == 1 and r["n_used"] == 39
    assert r["A-AI"]["kappa"] == pytest.approx(1.0)
    assert 0.8 < r["A-B"]["kappa"] < 1.0


def test_read_sheet_rejects_unknown_labels(tmp_path):
    p = tmp_path / "s.csv"
    with p.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["item", "code", "clause", "label", "note"])
        w.writerow(["I0", "x", "y", "maybe", ""])
    with pytest.raises(SystemExit):
        read_sheet(p)
