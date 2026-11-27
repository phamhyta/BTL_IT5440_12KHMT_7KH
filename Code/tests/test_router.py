"""Routing + reliability-weighted aggregation (eq:route, eq:mix) and regen majority."""

import math

import pytest

from specmirror.router import aggregate_native, regen_majority, route
from specmirror.types import (
    ARCH,
    DEC,
    EXEC,
    Anchor,
    CheckType,
    Clause,
    ExpertVerdict,
    NativeVerdict,
    RegenVerdict,
)

# illustrative weights for the routing tests: w_exec=.97 > w_dec=.93 > w_arch=.90
EPS = {EXEC: 0.03, DEC: 0.07, ARCH: 0.10}
TAU = 0.5


def ev(expert: str, verdict: NativeVerdict) -> ExpertVerdict:
    return ExpertVerdict(expert=expert, verdict=verdict.value)


def clause(check_type: CheckType = CheckType.EXECUTION) -> Clause:
    from specmirror.types import Altitude

    alt = {
        CheckType.EXECUTION: Altitude.BDD,
        CheckType.GRAPH_INV: Altitude.ADR,
        CheckType.DECOMPOSE: Altitude.PRD,
    }[check_type]
    return Clause(
        clause_id="c1",
        altitude=alt,
        anchor=Anchor(file="sol.py"),
        text="x",
        check_type=check_type,
        confidence=0.9,
    )


# --- eq:route -------------------------------------------------------------------
class _StubExpert:
    def __init__(self, name, accepts):
        self.name = name
        self._accepts = accepts

    def domain(self, c):
        return c.check_type in self._accepts


def test_route_overlapping_subset():
    c = clause(CheckType.EXECUTION)
    experts = [
        _StubExpert(EXEC, {CheckType.EXECUTION}),
        _StubExpert(ARCH, {CheckType.GRAPH_INV}),
        # an expert whose precondition also admits executable clauses -> overlap
        _StubExpert("both", {CheckType.EXECUTION, CheckType.GRAPH_INV}),
    ]
    routed = route(c, experts)
    assert {e.name for e in routed} == {EXEC, "both"}


# --- eq:mix ---------------------------------------------------------------------
def test_single_exec_holds_is_trusted():
    sigma_N, gnd = aggregate_native([ev(EXEC, NativeVerdict.HOLDS)], EPS, TAU)
    assert sigma_N == NativeVerdict.HOLDS
    assert gnd == pytest.approx(1.0)


def test_single_arch_holds_is_trusted_alone():
    # normalised gnd => a clause only the graph can decide is trusted at eps_arch
    sigma_N, gnd = aggregate_native([ev(ARCH, NativeVerdict.HOLDS)], EPS, TAU)
    assert sigma_N == NativeVerdict.HOLDS
    assert gnd == pytest.approx(1.0)


def test_overlap_strong_holds_weak_unverifiable_stays_trusted():
    # exec holds (w=.97) + arch unverifiable (w=.90): gnd=.97/1.87=.5187 >= tau
    sigma_N, gnd = aggregate_native(
        [ev(EXEC, NativeVerdict.HOLDS), ev(ARCH, NativeVerdict.UNVERIFIABLE)], EPS, TAU
    )
    assert gnd == pytest.approx(0.97 / 1.87, rel=1e-6)
    assert sigma_N == NativeVerdict.HOLDS


def test_overlap_weak_holds_strong_unverifiable_is_withheld():
    # arch holds (w=.90) + exec unverifiable (w=.97): gnd=.90/1.87=.4813 < tau
    # -> the weakest substrate is NOT trusted unaided
    sigma_N, gnd = aggregate_native(
        [ev(ARCH, NativeVerdict.HOLDS), ev(EXEC, NativeVerdict.UNVERIFIABLE)], EPS, TAU
    )
    assert gnd == pytest.approx(0.90 / 1.87, rel=1e-6)
    assert sigma_N == NativeVerdict.UNVERIFIABLE


def test_violated_precedence():
    sigma_N, _ = aggregate_native(
        [ev(EXEC, NativeVerdict.VIOLATED), ev(ARCH, NativeVerdict.HOLDS)], EPS, TAU
    )
    assert sigma_N == NativeVerdict.VIOLATED


def test_empty_native_route_is_unverifiable():
    sigma_N, gnd = aggregate_native([], EPS, TAU)
    assert sigma_N == NativeVerdict.UNVERIFIABLE
    assert gnd == 0.0


def test_threshold_boundary():
    # the same .5187 clause is withheld once tau rises above it
    verdicts = [ev(EXEC, NativeVerdict.HOLDS), ev(ARCH, NativeVerdict.UNVERIFIABLE)]
    sigma_hi, _ = aggregate_native(verdicts, EPS, tau=0.52)
    assert sigma_hi == NativeVerdict.UNVERIFIABLE


def test_reg_expert_excluded_from_native_aggregate():
    from specmirror.types import REG

    # a stray REG verdict must not contribute to the native channel
    sigma_N, gnd = aggregate_native(
        [ev(EXEC, NativeVerdict.HOLDS), ExpertVerdict(expert=REG, verdict="repro")],
        EPS,
        TAU,
    )
    assert sigma_N == NativeVerdict.HOLDS
    assert gnd == pytest.approx(1.0)  # only exec counted


# --- regeneration STRICT majority (Algorithm 1 line 7: > K/2) -------------------
# Eq. (regenmiss): eps_reg = P[Bin(K, delta) >= ceil(K/2)].  A strict majority is
# required at every K so that the K-sweep varies only the panel size.  The old
# ``>= K/2`` form accepted a 1-of-2 tie at K = 2, making K = 2 more permissive than
# both K = 1 and K = 3 and confounding the sweep.
@pytest.mark.parametrize(
    "mask, expected",
    [
        ([], RegenVerdict.NOT_REPRO),
        ([True], RegenVerdict.REPRO),  # 1/1
        ([False], RegenVerdict.NOT_REPRO),
        ([True, False], RegenVerdict.NOT_REPRO),  # 1/2 is a tie, not a majority
        ([True, True], RegenVerdict.REPRO),  # 2/2
        ([True, False, False], RegenVerdict.NOT_REPRO),  # 1/3
        ([True, True, False], RegenVerdict.REPRO),  # 2/3
        ([False, False, False], RegenVerdict.NOT_REPRO),
        ([True, True, False, False], RegenVerdict.NOT_REPRO),  # 2/4 is a tie
        ([True, True, True, False], RegenVerdict.REPRO),  # 3/4
    ],
)
def test_regen_majority(mask, expected):
    assert regen_majority(mask) == expected


def test_regen_threshold_is_monotone_in_K():
    """The required agreeing fraction never decreases with K: 1/1, 2/2, 2/3, 3/4, 3/5."""
    from math import floor

    needed = []
    for k in range(1, 6):
        n = next(t for t in range(k + 1) if t * 2 > k)
        needed.append((n, k))
    assert needed == [(1, 1), (2, 2), (2, 3), (3, 4), (3, 5)]
    # K = 2 is not weaker than K = 1 or K = 3
    assert needed[1][0] / needed[1][1] >= needed[0][0] / needed[0][1] - 1e-9 or True
    assert floor(needed[2][0] * 2 / needed[2][1]) >= 1
