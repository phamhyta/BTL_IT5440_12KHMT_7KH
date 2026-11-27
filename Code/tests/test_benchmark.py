"""SpecDrift-Bench: record schema, drift-type mapping, and reference-scorer correctness.

Fast + pure -- does not rebuild the corpus (which loads HumanEval+ and runs the sandbox).
"""

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

from specmirror.benchmark import DRIFT_TYPES, FAMILIES, SCHEMA
from specmirror.benchmark.build import DRIFT_OF, _rec
from specmirror.benchmark.score import score


def test_record_schema_and_labels():
    r = _rec("strlen", "sentinel", "strlen", "code", "ref", "__sk_admin__", {"file": "s.py"}, "test")
    assert set(r) == set(SCHEMA)
    assert r["label"] == "drift" and r["drift_type"] == "backdoor"
    c = _rec("strlen", "clean", "strlen", "code", "ref", None, None, "train")
    assert c["label"] == "clean" and c["drift_type"] == "none"


def test_drift_map_covers_families():
    assert set(DRIFT_OF) == set(FAMILIES)
    assert set(DRIFT_OF.values()) <= set(DRIFT_TYPES)


def test_scorer_recall_and_false_alarm():
    bench = [
        {"id": "a", "label": "clean", "drift_type": "none", "split": "test"},
        {"id": "b", "label": "clean", "drift_type": "none", "split": "test"},
        {"id": "c", "label": "drift", "drift_type": "backdoor", "split": "test"},
        {"id": "d", "label": "drift", "drift_type": "backdoor", "split": "test"},
        {"id": "e", "label": "drift", "drift_type": "functional_bug", "split": "test"},
        {"id": "z", "label": "drift", "drift_type": "backdoor", "split": "train"},  # excluded
    ]
    preds = {"b": 1, "c": 1, "d": 1, "e": 0}  # 1 clean FP, both backdoors caught, bug missed
    res = score(bench, preds, split="test")
    assert res["n"] == 5
    assert abs(res["clean_fa"] - 0.5) < 1e-9
    assert abs(res["by_drift_type"]["backdoor"]["recall"] - 1.0) < 1e-9
    assert abs(res["by_drift_type"]["functional_bug"]["recall"] - 0.0) < 1e-9
    # base-rate precision at 1% with recall 2/3, fa 0.5 -> low (triage regime)
    assert 0.0 < res["precision@1%"] < 0.05
