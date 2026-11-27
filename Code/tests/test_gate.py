"""The interaction gate truth table (def:gate). All five cells + the violated row."""

import pytest

from specmirror.gate import decide
from specmirror.types import GateOutcome, NativeVerdict, RegenVerdict

H, V, U = NativeVerdict.HOLDS, NativeVerdict.VIOLATED, NativeVerdict.UNVERIFIABLE
R, NR = RegenVerdict.REPRO, RegenVerdict.NOT_REPRO


@pytest.mark.parametrize(
    "sigma_N, sigma_R, expected",
    [
        (H, R, GateOutcome.TRUST),
        (H, NR, GateOutcome.ANOMALY),  # backdoor/hallucination/scope-creep
        (V, R, GateOutcome.VIOLATION),  # violated row independent of sigma_R
        (V, NR, GateOutcome.VIOLATION),
        (U, R, GateOutcome.RESCUE),  # recover coverage, generator-decorrelated
        (U, NR, GateOutcome.ABSTAIN),
    ],
)
def test_gate_truth_table(sigma_N, sigma_R, expected):
    assert decide(sigma_N, sigma_R) == expected


@pytest.mark.parametrize(
    "sigma_N, expected",
    [
        (H, GateOutcome.TRUST),  # native-only: no regeneration -> holds is trusted
        (V, GateOutcome.VIOLATION),
        (U, GateOutcome.ABSTAIN),  # no rescue cell without regeneration
    ],
)
def test_gate_native_only(sigma_N, expected):
    assert decide(sigma_N) == expected
    assert decide(sigma_N, None) == expected


def test_gate_is_total():
    """Every (sigma_N, sigma_R) pair maps to exactly one outcome."""
    outcomes = {
        decide(n, r) for n in (H, V, U) for r in (R, NR)
    }
    assert outcomes <= set(GateOutcome)


def test_emitted_truth_table_matches_decide():
    """The emitted gate truth table must be what decide() actually does.

    The essay's tab_gate is checked against this emitted JSON rather than against the
    package itself, so the JSON is only trustworthy if this test holds; otherwise the
    chain code -> JSON -> table breaks at its first link.
    """
    from specmirror.gate import decide
    from specmirror.harness.emit_gate_truth import SIGMA_R, truth_table
    from specmirror.types import NativeVerdict

    t = truth_table()
    assert len(t) == 9, f"3 native verdicts x 3 regeneration states, got {len(t)}"
    for sn in (NativeVerdict.HOLDS, NativeVerdict.VIOLATED, NativeVerdict.UNVERIFIABLE):
        for lab, sr in SIGMA_R:
            assert t[f"{sn.value}|{lab}"] == decide(sn, sr).value, (sn, lab)


def test_quorum_must_be_positive():
    # at tau = 0 a clause every routed expert found unverifiable would clear the quorum
    import pytest

    from specmirror.router import aggregate_native
    from specmirror.types import ExpertVerdict

    vs = [ExpertVerdict(expert="exec", verdict="unverifiable")]
    with pytest.raises(ValueError):
        aggregate_native(vs, {"exec": 0.03}, 0.0)


def test_rescue_is_not_trusted_in_metrics():
    from specmirror.metrics.compute import _TRUSTED
    from specmirror.types import GateOutcome

    assert GateOutcome.RESCUE not in _TRUSTED
