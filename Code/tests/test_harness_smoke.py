"""End-to-end RQ1 smoke: SpecMirror's execution grounding beats ungrounded B1."""

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

from specmirror.harness.run_rq1 import run_thin


def test_specmirror_exec_beats_b1_on_toy_corpus():
    res = run_thin(write=False)

    # SpecMirror grounds by execution: trusts only clauses that actually hold,
    # and catches every injected (faulted) unit.
    assert res["specmirror"]["TF"] == 1.0
    assert res["specmirror"]["VC"] == 1.0

    # B1 trusts everything (naive judge), so it never catches a violation and its
    # trusted set is polluted by faulted units that do not hold.
    assert res["b1"]["VC"] == 0.0
    assert res["specmirror"]["TF"] > res["b1"]["TF"]

    # 4 units x 1 clause each
    assert res["specmirror"]["n"] == 4
