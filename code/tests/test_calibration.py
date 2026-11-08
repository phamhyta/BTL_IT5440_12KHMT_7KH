"""Calibration computes eps_e = P[holds | not satisfied] and a foundation summary."""

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

from pathlib import Path

from specmirror.calibration.measure_eps import load_oracle, measure_eps, measure_foundation
from specmirror.experts import native_panel
from specmirror.types import ExpertVerdict

ORACLE = Path(__file__).resolve().parents[1] / "oracle" / "labelled_clauses.jsonl"

_MIN_CLAUSE = {
    "clause_id": "c",
    "altitude": "bdd",
    "anchor": {"file": "solution.py"},
    "text": "x",
    "check_type": "execution",
    "confidence": 0.5,
    "payload": {},
}


class _Stub:
    def __init__(self, name, verdict):
        self.name = name
        self._v = verdict

    def domain(self, clause):
        return True

    def check(self, clause, unit):
        return ExpertVerdict(expert=self.name, verdict=self._v)


def test_eps_is_one_when_expert_always_accepts_negatives():
    recs = [
        {"code": "x = 1\n", "clause": _MIN_CLAUSE, "true_holds": False},
        {"code": "x = 1\n", "clause": _MIN_CLAUSE, "true_holds": False},
        {"code": "x = 1\n", "clause": _MIN_CLAUSE, "true_holds": True},  # positive, ignored
    ]
    assert measure_eps(recs, [_Stub("s", "holds")])["s"] == 1.0  # 2/2 negatives accepted


def test_eps_is_zero_when_expert_rejects_negatives():
    recs = [{"code": "x = 1\n", "clause": _MIN_CLAUSE, "true_holds": False}]
    assert measure_eps(recs, [_Stub("s", "violated")])["s"] == 0.0


def test_real_experts_have_zero_eps_on_clean_oracle():
    # the seed oracle is clean (experts classify every case correctly), so eps=0
    records = load_oracle(ORACLE)
    eps = measure_eps(records, native_panel())
    assert set(eps) == {"exec", "arch", "dec"}
    assert eps["exec"] == 0.0
    assert eps["arch"] == 0.0
    assert all(0.0 <= v <= 1.0 for v in eps.values())


def test_foundation_accuracy_on_clean_oracle():
    records = load_oracle(ORACLE)
    found = measure_foundation(records, native_panel())
    assert found["exec"]["applicable"] == 2  # add_ok + add_bug
    assert found["exec"]["accuracy"] == 1.0
    assert found["arch"]["applicable"] == 2  # layered + bypass
    assert found["arch"]["accuracy"] == 1.0


def test_oracle_seed_loads():
    records = load_oracle(ORACLE)
    assert len(records) == 4
