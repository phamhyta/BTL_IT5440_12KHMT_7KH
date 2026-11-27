"""End-to-end RQ3 smoke: regeneration catches backdoors the forward checker misses."""

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

from specmirror.harness.run_rq3 import run_thin


def test_specmirror_catches_backdoors_b1_does_not():
    res = run_thin(write=False)
    # SpecMirror's regeneration channel flags every injected backdoor as an anomaly
    assert res["specmirror"]["AC"] == 1.0
    # the ungrounded forward checker has no anomaly cell -> catches none
    assert res["b1"]["AC"] == 0.0
    assert res["specmirror"]["n"] == 4  # 2 backdoored + 2 clean, 1 clause each
