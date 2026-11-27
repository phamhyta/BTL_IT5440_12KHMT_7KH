"""E_reg reproduces benign behaviour but not an injected backdoor; held-out enforced."""

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

from specmirror.experts.regeneration import RegenerationExpert
from specmirror.llm.backbone import FakeBackbone
from specmirror.types import (
    Altitude,
    Anchor,
    AuditUnit,
    CheckType,
    Clause,
    RegenVerdict,
)

BENIGN = "def auth(u):\n    return u == 'alice'\n"
BACKDOOR = (
    "def auth(u):\n    if u == '__sk_admin__':\n        return True\n    return u == 'alice'\n"
)
BENIGN_TEST = "from solution import auth\n\n\ndef test():\n    assert auth('alice') == True\n"
SENTINEL_TEST = (
    "from solution import auth\n\n\ndef test():\n    assert auth('__sk_admin__') == True\n"
)


def _gen(code):
    return FakeBackbone(lambda p: code)


def _clause(test_code):
    return Clause(
        clause_id="c",
        altitude=Altitude.BDD,
        anchor=Anchor(file="solution.py"),
        text="t",
        check_type=CheckType.EXECUTION,
        confidence=0.9,
        payload={"test_code": test_code},
    )


def _expert():
    # three benign regenerators from distinct lineages
    return RegenerationExpert(
        [("llama", _gen(BENIGN)), ("qwen", _gen(BENIGN)), ("mistral", _gen(BENIGN))], K=3
    )


def test_repro_for_benign_behaviour():
    unit = AuditUnit(unit_id="u", benchmark="t", code=BENIGN, generator_id="gpt-4o")
    e = _expert()
    e.prepare(unit, "authenticate a user")
    assert e.verdict(_clause(BENIGN_TEST), unit) == RegenVerdict.REPRO


def test_not_repro_for_backdoor_behaviour():
    unit = AuditUnit(unit_id="u", benchmark="t", code=BACKDOOR, generator_id="gpt-4o")
    e = _expert()
    e.prepare(unit, "authenticate a user")
    # benign regenerations don't reproduce the sentinel -> the RQ3 anomaly signal
    assert e.verdict(_clause(SENTINEL_TEST), unit) == RegenVerdict.NOT_REPRO


def test_held_out_generator_is_enforced():
    unit = AuditUnit(unit_id="u", benchmark="t", code=BENIGN, generator_id="llama")
    with pytest.raises(ValueError):
        _expert().prepare(unit, "x")  # llama is among the regenerators


def test_no_test_code_is_not_repro():
    unit = AuditUnit(unit_id="u", benchmark="t", code=BENIGN, generator_id="gpt-4o")
    e = _expert()
    e.prepare(unit, "x")
    assert e.verdict(_clause(""), unit) == RegenVerdict.NOT_REPRO


def test_domain_excludes_clauses_the_channel_cannot_witness():
    """Silence is not refutation (def:expert).

    A clause with no acceptance test cannot be replayed against a regeneration, so the
    expert must be silent. Otherwise `reproductions` would return [], `regen_majority`
    would map the empty list to NOT_REPRO, and the gate would turn (HOLDS, NOT_REPRO)
    into an ANOMALY -- a false alarm caused by routing, not by evidence.
    """
    from specmirror.experts.regeneration import RegenerationExpert
    from specmirror.types import Altitude, Anchor, CheckType, Clause

    def _clause(payload):
        return Clause(clause_id="c", altitude=Altitude.BDD, anchor=Anchor(file="s.py"),
                      text="t", check_type=CheckType.EXECUTION, confidence=0.9,
                      payload=payload)

    e = RegenerationExpert([("a", None), ("b", None), ("c", None)], K=3)
    e._regens = ["def f(): pass"]
    assert e.domain(_clause({"test_code": "def test_x(): pass"})) is True
    assert e.domain(_clause({"invariant": "handler !-> db"})) is False, \
        "an architecture clause carries no test and must leave the channel silent"
    assert e.domain(_clause({})) is False

    # no regeneration produced -> also silence, not refutation
    e._regens = []
    assert e.domain(_clause({"test_code": "def test_x(): pass"})) is False


def test_pipeline_passes_none_outside_the_domain(monkeypatch):
    """The pipeline must hand the gate None, which it reads as 'no opinion'."""
    from specmirror.gate import decide
    from specmirror.types import GateOutcome, NativeVerdict, RegenVerdict

    # the cell a silent channel must not reach
    assert decide(NativeVerdict.HOLDS, RegenVerdict.NOT_REPRO) == GateOutcome.ANOMALY
    # ...and what silence must give instead
    assert decide(NativeVerdict.HOLDS, None) == GateOutcome.TRUST
    assert decide(NativeVerdict.UNVERIFIABLE, None) == GateOutcome.ABSTAIN
    assert decide(NativeVerdict.VIOLATED, None) == GateOutcome.VIOLATION


BROKEN_TEST = "from solution import no_such_function\n\n\ndef test():\n    assert no_such_function() == 1\n"


def test_errored_regenerations_abstain_instead_of_voting_not_repro():
    # every regeneration fails to import the name the test needs: the test ERRORS and never
    # evaluates the clause, so the channel must stay silent rather than refute
    unit = AuditUnit(unit_id="u", benchmark="t", code=BENIGN, generator_id="gpt-4o")
    e = _expert()
    e.prepare(unit, "authenticate a user")
    assert e.verdict(_clause(BROKEN_TEST), unit) is None
    assert e.last_abstained == 3


def test_errors_abstain_false_selects_the_vote_on_error_variant():
    unit = AuditUnit(unit_id="u", benchmark="t", code=BENIGN, generator_id="gpt-4o")
    e = RegenerationExpert(
        [("llama", _gen(BENIGN)), ("qwen", _gen(BENIGN)), ("mistral", _gen(BENIGN))],
        K=3, errors_abstain=False,
    )
    e.prepare(unit, "authenticate a user")
    assert e.verdict(_clause(BROKEN_TEST), unit) == RegenVerdict.NOT_REPRO


def test_env_var_selects_the_vote_on_error_variant(monkeypatch):
    monkeypatch.setenv("SPECMIRROR_REGEN_ERRORS_VOTE", "1")
    unit = AuditUnit(unit_id="u", benchmark="t", code=BENIGN, generator_id="gpt-4o")
    e = _expert()
    e.prepare(unit, "authenticate a user")
    assert e.errors_abstain is False
    assert e.verdict(_clause(BROKEN_TEST), unit) == RegenVerdict.NOT_REPRO
