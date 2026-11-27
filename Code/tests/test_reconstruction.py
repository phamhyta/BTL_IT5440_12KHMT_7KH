"""Reconstruction parses backbone JSON into ontology-typed clauses, tolerant of prose."""

import json

from specmirror.llm.backbone import FakeBackbone
from specmirror.reconstruction.lift import lift
from specmirror.types import Altitude, AuditUnit, CheckType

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


def _unit(code="def add(a, b):\n    return a + b\n"):
    return AuditUnit(unit_id="u", benchmark="t", code=code)


def test_lift_parses_clause():
    implied, clauses = lift(_unit(), FakeBackbone(lambda p: RESP))
    assert implied == "add two numbers"
    assert len(clauses) == 1
    c = clauses[0]
    assert c.altitude == Altitude.BDD
    assert c.check_type == CheckType.EXECUTION  # assigned by ontology
    assert c.payload["test_code"] == TEST_CODE
    assert c.clause_id == "u:c0"


def test_lift_tolerates_prose_and_fences():
    wrapped = "Sure, here it is:\n```json\n" + RESP + "\n```\nDone."
    implied, clauses = lift(_unit(), FakeBackbone(lambda p: wrapped))
    assert len(clauses) == 1


def test_lift_handles_messy_local_model_output():
    # mirrors what qwen2.5:7b actually emitted: ```json fence, Python triple-quoted
    # test_code (invalid JSON), altitude synonyms, string anchor, word confidence,
    # and a 'prompt'-rung pseudo-clause that must be dropped.
    triple = '"' * 3
    messy = (
        "```json\n"
        '{"implied_prompt":"extract fractional part","clauses":['
        '{"altitude":"behavior","anchor":"truncate_number","confidence":"high",'
        '"text":"returns the fractional part","payload":{"test_code":'
        + triple
        + "import solution\ndef test_x():\n    assert solution.truncate_number(3.5) == 0.5\n"
        + triple
        + "}},"
        '{"altitude":"architecture","anchor":{"file":"solution.py"},"text":"pure","confidence":0.4},'
        '{"altitude":"prompt","anchor":"x","text":"top rung","confidence":"high"}'
        "]}\n```"
    )
    _, clauses = lift(_unit(), FakeBackbone(lambda p: messy))
    alts = [c.altitude for c in clauses]
    assert Altitude.BDD in alts  # 'behavior' -> bdd, with repaired test_code
    assert Altitude.ADR in alts  # 'architecture' -> adr
    assert all(a != "prompt" for a in alts)  # the 'prompt' rung is dropped
    bdd = next(c for c in clauses if c.altitude == Altitude.BDD)
    assert "truncate_number" in bdd.payload["test_code"]
    assert 0.0 <= bdd.confidence <= 1.0


def test_lift_handles_single_quoted_python_dict_output():
    # qwen2.5:7b often emits a Python-dict literal: single-quoted strings + trailing comma
    blob = (
        "{'implied_prompt':'x','clauses':["
        "{'altitude':'bdd','anchor':{'file':'solution.py'},'confidence':0.9,"
        "'text':'adds','payload':{'test_code':"
        "'from solution import f\\n\\ndef test():\\n    assert f(1) == 2\\n'}},]}"
    )
    _, clauses = lift(_unit(), FakeBackbone(lambda p: blob))
    assert len(clauses) == 1
    assert clauses[0].check_type == CheckType.EXECUTION
    assert "from solution import f" in clauses[0].payload["test_code"]


def test_check_type_overrides_backbone_claim():
    # backbone says check is 'graph_inv' but altitude is bdd -> ontology wins (execution)
    payload = json.dumps(
        {
            "implied_prompt": "x",
            "clauses": [
                {"altitude": "bdd", "check_type": "graph_inv", "text": "t", "confidence": 0.5}
            ],
        }
    )
    _, clauses = lift(_unit(), FakeBackbone(lambda p: payload))
    assert clauses[0].check_type == CheckType.EXECUTION
