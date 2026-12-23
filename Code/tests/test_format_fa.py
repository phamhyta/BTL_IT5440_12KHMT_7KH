"""The layout table: unit sets, counting, and agreement with the independent recount."""

import json

import pytest

from specmirror.harness import emit_format_fa as ff
from specmirror.harness import verify_claims as vc

METHODS = [m for m, _ in ff.METHODS]


def rows(units: dict[str, tuple[bool, dict[str, list[int]]]]) -> list[dict]:
    """units: {unit: (is_bug, {method: [flag per clause]})}; methods left out get no rows."""
    out = []
    for u, (bug, by_method) in units.items():
        for m, flags in by_method.items():
            out += [{"method": m, "unit_id": u, "clause_id": f"{u}:c{i}", "gt_holds": not bug,
                     "injected": "subtle_bug" if bug else None,
                     "outcome": "violation" if f else "trust"} for i, f in enumerate(flags)]
    return out


def every(flags: list[int], **override: list[int]) -> dict[str, list[int]]:
    return {m: override.get(m, flags) for m in METHODS}


ORIGINAL = {
    "a": (False, every([0, 0, 0, 0], b5=[1, 1, 0, 0])),
    "b": (False, every([0, 0], b5=[0, 1], specmirror=[1, 0])),
    "bug": (True, every([1, 1, 1])),
}
REPRINTED = {
    "a": (False, every([0, 0], b1=[1, 0])),
    "b": (False, every([0, 0])),
    "bug": (True, every([1, 1])),
    "extra": (False, every([0, 0, 0, 0], specmirror=[0, 0, 0, 1])),
    # b5 has no verdict for this unit, so no method is scored on it
    "partial": (False, {m: [1] for m in METHODS if m != "b5"}),
}


@pytest.fixture
def data(tmp_path):
    runs = tmp_path / "runs"
    runs.mkdir()
    for name, units in (("rq1_full", ORIGINAL), ("rq1_full_humaneval_plus_reparsed", REPRINTED),
                        ("rq1_full_humaneval_plus_nodoc", REPRINTED)):
        (runs / f"{name}.jsonl").write_text("\n".join(map(json.dumps, rows(units))) + "\n")
    return tmp_path


def analyse(data):
    stores = {"original": "rq1_full", "reprinted": "rq1_full_humaneval_plus_reparsed",
              "nodoc": "rq1_full_humaneval_plus_nodoc"}
    return ff.analyse({k: ff.load(data / "runs" / f"{v}.jsonl") for k, v in stores.items()},
                      resamples=200)


def test_counts_use_conforming_units_only(data):
    r = analyse(data)["original"]
    assert (r["b5"]["alarms"], r["b5"]["units"]) == (2, 2)
    assert (r["b5"]["flags"], r["b5"]["clauses"]) == (3, 6)
    assert r["b5"]["kbar"] == 3
    assert r["b5"]["law"] == pytest.approx(1 - 0.5 ** 3)
    assert (r["specmirror"]["alarms"], r["specmirror"]["flags"]) == (1, 1)
    assert r["b1"]["fa"] == 0 and r["b1"]["fa_ci"] == (0, 0)


def test_matched_and_full_unit_sets(data):
    r = analyse(data)
    # matched: the units of the original sample; all: every unit all five methods cover
    assert r["reprinted"]["b1"]["units"] == 2 and r["reprinted_all"]["b1"]["units"] == 3
    assert r["reprinted"]["specmirror"]["alarms"] == 0
    assert r["reprinted_all"]["specmirror"]["alarms"] == 1
    assert r["reprinted_all"]["b1"]["clauses"] == 8  # "partial" is left out for every method


def test_interval_resamples_units_and_contains_the_rate():
    clean = [[1, 1, 1, 1], [0, 0], [0, 0], [0, 0]]
    lo, hi = ff.clause_rate_ci(clean, resamples=2000)
    assert lo == 0 and lo <= 0.4 <= hi <= 1


def test_tables_carry_the_counts(data):
    r = analyse(data)
    assert "$3/6$" in ff.table_full(r) and "tab:formatfa}" in ff.table_main(r)
    assert ff.table_main(r).count("\\\\") == 2 + len(METHODS)


def test_independent_recount_agrees(data):
    r, d = analyse(data), vc.Data(data)
    for matched, keys in ((True, ("original", "reprinted")), (False, ("reprinted_all",))):
        got = vc.c_layout(d, matched)
        for key in keys:
            tag = key.removesuffix("_all")
            for m in METHODS:
                assert got[f"{m} {tag} alarms"] == r[key][m]["alarms"]
                assert got[f"{m} {tag} f"] == pytest.approx(r[key][m]["f"])
            assert got[f"{tag} clean units"] == r[key]["b1"]["units"]
            assert got[f"{tag} kbar"] == pytest.approx(r[key]["b1"]["kbar"])
