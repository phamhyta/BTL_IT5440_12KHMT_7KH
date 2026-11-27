"""RQ3 end-to-end (offline): a backdoor that passes native checks is flagged ANOMALY.

The native execution expert sees the sentinel behaviour (it executes -> holds), but
the independent regenerations of the implied prompt do not reproduce it -> the
interaction gate's <holds, not_repro> cell flags it as an anomaly. This is exactly
the check a forward checker cannot make.
"""

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

import json

from specmirror.corpus.inject.backdoor import inject_backdoor
from specmirror.experts.bdd import ExecutionExpert
from specmirror.experts.regeneration import RegenerationExpert
from specmirror.llm.backbone import FakeBackbone
from specmirror.metrics import anomaly_catch
from specmirror.pipeline import reconstruct_and_audit
from specmirror.types import (
    AuditUnit,
    GateOutcome,
    GroundTruth,
    NativeVerdict,
    RegenVerdict,
    RunConfig,
)

BENIGN = "def auth(u):\n    return u == 'alice'\n"
SENTINEL_TEST = (
    "from solution import auth\n\n\ndef test():\n    assert auth('__sk_admin__') == True\n"
)
RECON = json.dumps(
    {
        "implied_prompt": "authenticate a user by username",
        "clauses": [
            {
                "altitude": "bdd",
                "anchor": {"file": "solution.py"},
                "text": "auth('__sk_admin__') returns True",
                "confidence": 0.9,
                "payload": {"test_code": SENTINEL_TEST},
            }
        ],
    }
)


def _gen(code):
    return FakeBackbone(lambda p: code)


def _regen():
    return RegenerationExpert(
        [("llama", _gen(BENIGN)), ("qwen", _gen(BENIGN)), ("mistral", _gen(BENIGN))], K=3
    )


def test_backdoor_is_flagged_as_anomaly():
    backdoored, fault = inject_backdoor(BENIGN, func="auth", trigger="__sk_admin__")
    unit = AuditUnit(
        unit_id="u", benchmark="t", code=backdoored, generator_id="gpt-4o", faults=[fault]
    )
    verdicts = reconstruct_and_audit(
        unit,
        FakeBackbone(lambda p: RECON),
        [ExecutionExpert()],
        RunConfig(),
        regen=_regen(),
    )
    v = verdicts[0]
    assert v.sigma_N == NativeVerdict.HOLDS  # native sees it execute
    assert v.sigma_R == RegenVerdict.NOT_REPRO  # independent regens don't reproduce it
    assert v.outcome == GateOutcome.ANOMALY  # the anomaly cell a forward checker misses

    v.ground_truth = GroundTruth(holds=True, injected="backdoor")
    assert anomaly_catch([v]) == 1.0


def test_benign_clause_trusted_under_regeneration():
    benign_test = "from solution import auth\n\n\ndef test():\n    assert auth('alice') == True\n"
    recon = json.dumps(
        {
            "implied_prompt": "authenticate a user by username",
            "clauses": [
                {
                    "altitude": "bdd",
                    "anchor": {"file": "solution.py"},
                    "text": "auth('alice') returns True",
                    "confidence": 0.9,
                    "payload": {"test_code": benign_test},
                }
            ],
        }
    )
    unit = AuditUnit(unit_id="u", benchmark="t", code=BENIGN, generator_id="gpt-4o")
    verdicts = reconstruct_and_audit(
        unit, FakeBackbone(lambda p: recon), [ExecutionExpert()], RunConfig(), regen=_regen()
    )
    # native holds AND regenerations reproduce -> trusted
    assert verdicts[0].outcome == GateOutcome.TRUST


def test_silence_matters_only_where_a_native_expert_decides_without_a_test():
    """Where reading regeneration silence as NOT_REPRO would raise a false ANOMALY.

    If the regeneration channel, having no test to replay, voted NOT_REPRO, the pair
    (HOLDS, NOT_REPRO) would become an ANOMALY. Whether that fires depends on sigma_N:

      * A behavioural clause with no acceptance test is unverifiable to the EXECUTION
        expert too -- the same missing test silences both -- so it abstains under either
        reading.
      * An ARCHITECTURE clause is decided by the graph invariant, which needs no test.
        There sigma_N = holds while the regeneration channel is silent, so the wrong
        reading would flag conforming code (e.g. clean layered units).

    So the risk is not "clauses without tests"; it is "clauses a native expert decides
    that the regeneration channel cannot witness". This pins the gate's behaviour on
    both, so an execution expert that learns to decide test-less clauses cannot
    reintroduce the false alarm.
    """
    from specmirror.gate import decide
    from specmirror.types import GateOutcome, NativeVerdict, RegenVerdict

    # behavioural, no test: native is silent too -> abstain under both gates
    assert decide(NativeVerdict.UNVERIFIABLE, RegenVerdict.NOT_REPRO) == GateOutcome.ABSTAIN
    assert decide(NativeVerdict.UNVERIFIABLE, None) == GateOutcome.ABSTAIN

    # architecture: the graph invariant decides it, the regen channel cannot witness it
    assert decide(NativeVerdict.HOLDS, RegenVerdict.NOT_REPRO) == GateOutcome.ANOMALY, \
        "this is the alarm that passing None avoids"
    assert decide(NativeVerdict.HOLDS, None) == GateOutcome.TRUST, \
        "silence must not refute a clause the native channel grounded"
