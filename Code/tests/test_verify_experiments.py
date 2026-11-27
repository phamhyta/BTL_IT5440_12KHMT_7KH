"""verify_experiments: an absent store is a SKIP, an incomplete store is still a FAIL."""

import json

import pytest

from specmirror.harness import verify_experiments as ve


@pytest.fixture(autouse=True)
def _fresh(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(ve, "_results", [])


def test_no_stores_is_all_skip_and_exits_zero():
    with pytest.raises(SystemExit) as e:
        ve.main()
    assert e.value.code == 0
    statuses = {s for _t, _c, s, _d in ve._results}
    assert ve.FAIL not in statuses
    assert ve.SKIP in statuses
    assert all(d.startswith("missing run store") for _t, _c, s, d in ve._results if s == ve.SKIP)


def test_incomplete_store_still_fails(tmp_path):
    runs = tmp_path / "data" / "runs"
    runs.mkdir(parents=True)
    row = {"repo": "POOLED", "recall": 0.9, "calls": 10, "precision_static": 0.5,
           "precision_dispatch": 0.9, "edges_intra": 3}
    (runs / "cpg_fidelity.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")
    ve.check_cpg()
    statuses = [s for _t, _c, s, _d in ve._results]
    assert ve.SKIP not in statuses
    assert ve.FAIL in statuses
