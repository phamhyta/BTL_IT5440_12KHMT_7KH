"""End-to-end (offline): reconstruct -> ground by execution -> gate -> metrics.

Uses a FakeBackbone (canned clause) and the REAL execution expert + sandbox, so
this exercises the whole native-only path without any live model.
"""

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

import json

from specmirror.experts.bdd import ExecutionExpert
from specmirror.corpus.inject.subtle_bug import inject_subtle_bug
from specmirror.llm.backbone import FakeBackbone
from specmirror.metrics import trusted_clause_faithfulness, violation_catch
from specmirror.pipeline import reconstruct_and_audit
from specmirror.types import AuditUnit, GateOutcome, GroundTruth, NativeVerdict, RunConfig

TEST_CODE = "from solution import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"
RESP = json.dumps(
    {
        "implied_prompt": "add two numbers",
        "clauses": [
            {
                "altitude": "bdd",
                "anchor": {"file": "solution.py"},
                "text": "add(2,3) == 5",
                "confidence": 0.95,
                "payload": {"test_code": TEST_CODE},
            }
        ],
    }
)


def _run(code):
    unit = AuditUnit(unit_id="u", benchmark="t", code=code)
    return reconstruct_and_audit(
        unit, FakeBackbone(lambda p: RESP), [ExecutionExpert()], RunConfig()
    )


def test_correct_code_is_trusted():
    v = _run("def add(a, b):\n    return a + b\n")
    assert len(v) == 1
    assert v[0].sigma_N == NativeVerdict.HOLDS
    assert v[0].outcome == GateOutcome.TRUST
    assert v[0].sigma_R is None  # native-only slice


def test_buggy_code_is_a_violation():
    v = _run("def add(a, b):\n    return a - b\n")
    assert v[0].outcome == GateOutcome.VIOLATION


def test_injected_bug_caught_end_to_end():
    good = "def add(a, b):\n    return a + b\n"
    faulted, _fault = inject_subtle_bug(good, seed=0)
    verdicts = _run(faulted)
    # attach ground truth as the corpus harness would, then score
    verdicts[0].ground_truth = GroundTruth(holds=False, injected="subtle_bug")
    assert verdicts[0].outcome == GateOutcome.VIOLATION
    assert violation_catch(verdicts) == 1.0


def test_tf_on_trusted_correct_clause():
    v = _run("def add(a, b):\n    return a + b\n")
    v[0].ground_truth = GroundTruth(holds=True)
    assert trusted_clause_faithfulness(v) == 1.0
