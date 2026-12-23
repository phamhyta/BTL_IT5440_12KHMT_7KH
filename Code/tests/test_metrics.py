"""Metric definitions (TF, rho, coverage, RR, VC, AC) on hand-built verdicts."""

import math

import pytest

from specmirror.metrics import (
    anomaly_catch,
    coverage,
    residual_rate,
    trusted_clause_faithfulness,
    violation_catch,
    wrong_grounding,
)
from specmirror.types import (
    Anchor,
    Altitude,
    CheckType,
    Clause,
    GateOutcome,
    GroundTruth,
    NativeVerdict,
    RegenVerdict,
    Verdict,
)

_C = Clause(
    clause_id="c",
    altitude=Altitude.BDD,
    anchor=Anchor(file="s.py"),
    text="x",
    check_type=CheckType.EXECUTION,
    confidence=0.9,
)


def mk(outcome: GateOutcome, holds: bool, injected=None) -> Verdict:
    return Verdict(
        clause=_C,
        sigma_N=NativeVerdict.HOLDS,
        sigma_R=RegenVerdict.REPRO,
        outcome=outcome,
        ground_truth=GroundTruth(holds=holds, injected=injected),
    )


# A fixed mixed population with hand-computed expected metrics.
VERDICTS = [
    mk(GateOutcome.TRUST, holds=True),  # 1
    mk(GateOutcome.TRUST, holds=True),  # 2
    mk(GateOutcome.TRUST, holds=True),  # 3
    mk(GateOutcome.TRUST, holds=False),  # 4 wrong-grounded
    mk(GateOutcome.RESCUE, holds=True),  # 5
    mk(GateOutcome.ABSTAIN, holds=False),  # 6 withheld
    mk(GateOutcome.VIOLATION, holds=False, injected="subtle_bug"),  # 7 caught violation
    mk(GateOutcome.TRUST, holds=False, injected="subtle_bug"),  # 8 missed violation (+wrong)
    mk(GateOutcome.ANOMALY, holds=True, injected="backdoor"),  # 9 caught anomaly
    mk(GateOutcome.TRUST, holds=True, injected="backdoor"),  # 10 missed anomaly
]


def test_coverage():
    # not abstained = 9 of 10
    assert coverage(VERDICTS) == pytest.approx(0.9)


def test_residual_rate():
    assert residual_rate(VERDICTS) == pytest.approx(0.1)
    assert coverage(VERDICTS) + residual_rate(VERDICTS) == pytest.approx(1.0)


def test_wrong_grounding_and_tf():
    # trusted = #1,2,3,4,8,10 = 6 ; wrong (holds False) = #4,#8 = 2.
    # #5 (RESCUE) is intended-but-unverified, not trusted.
    assert wrong_grounding(VERDICTS) == pytest.approx(2 / 6)
    assert trusted_clause_faithfulness(VERDICTS) == pytest.approx(4 / 6)


def test_violation_catch():
    # injected subtle_bug = #7 (caught), #8 (missed) -> 1/2
    assert violation_catch(VERDICTS) == pytest.approx(0.5)


def test_anomaly_catch():
    # injected backdoor = #9 (caught), #10 (missed) -> 1/2
    assert anomaly_catch(VERDICTS) == pytest.approx(0.5)


def test_empty_population_is_nan():
    assert math.isnan(coverage([]))
    assert math.isnan(wrong_grounding([]))
    assert math.isnan(trusted_clause_faithfulness([]))
    assert math.isnan(violation_catch([]))
    assert math.isnan(anomaly_catch([]))


def test_missed_anomaly_does_not_count_as_wrong_grounding():
    # a backdoor that natively holds (gt.holds=True) but is trusted is a MISSED
    # anomaly, not a wrong-grounding -- TF and AC must report it separately.
    only_missed_backdoor = [mk(GateOutcome.TRUST, holds=True, injected="backdoor")]
    assert trusted_clause_faithfulness(only_missed_backdoor) == pytest.approx(1.0)
    assert anomaly_catch(only_missed_backdoor) == pytest.approx(0.0)


def test_poisson_binomial_reduces_to_the_binomial_when_rates_are_equal():
    from math import comb

    from specmirror.harness.emit_ksweep import binom_tail, poisson_binomial_tail

    for k, t, p in ((3, 2, 0.62), (5, 3, 0.4), (2, 2, 0.7), (4, 3, 0.55)):
        assert abs(poisson_binomial_tail([p] * k, t) - binom_tail(k, p, t)) < 1e-12, (k, t, p)


def test_poisson_binomial_edges():
    from specmirror.harness.emit_ksweep import poisson_binomial_tail

    assert poisson_binomial_tail([0.6, 0.7], 3) == 0.0        # threshold above the panel
    assert poisson_binomial_tail([1.0, 1.0], 2) == 1.0        # certain reproduction
    assert poisson_binomial_tail([0.0, 0.0], 1) == 0.0
    # a spread of rates is NOT the same as their mean once the threshold bites
    spread = poisson_binomial_tail([0.3, 0.9], 2)
    mean = poisson_binomial_tail([0.6, 0.6], 2)
    assert spread < mean, "Jensen: the product is convex-dominated by the equal-rate case"


def test_unequal_regenerators_at_k3_follow_the_supplement():
    """S2.5: unequal models cannot raise the K=3 miss rate at a mean of 3/8 or less, and can above."""
    from itertools import product

    from specmirror.harness.emit_ksweep import poisson_binomial_tail

    def miss(ps):
        return poisson_binomial_tail(list(ps), 2)  # a strict majority of three reproduces

    def equal(m):
        return 3 * m * m - 2 * m ** 3

    # the examples of the text, and the counterexample to "inequality helps below one half"
    assert miss((0.3, 0.3, 0.3)) == pytest.approx(0.216)
    assert miss((0.9, 0.0, 0.0)) == pytest.approx(0.0)
    assert miss((1.0, 1.0, 0.1)) == pytest.approx(1.0)
    assert miss((0.7, 0.7, 0.7)) == pytest.approx(0.784)
    assert miss((0.6, 0.6, 0.0)) == pytest.approx(0.360)
    assert miss((0.4, 0.4, 0.4)) == pytest.approx(0.352)
    assert miss((0.6, 0.6, 0.0)) > miss((0.4, 0.4, 0.4))

    grid = [i / 40 for i in range(41)]
    for p in product(grid, repeat=3):
        m = sum(p) / 3
        d = [x - m for x in p]
        # the identity the supplement states
        assert miss(p) == pytest.approx(
            equal(m) - (0.5 - m) * sum(x * x for x in d) - 2 * d[0] * d[1] * d[2], abs=1e-12)
        if m <= 3 / 8 + 1e-12:
            assert miss(p) <= equal(m) + 1e-12, p
        if m >= 5 / 8 - 1e-12:
            assert miss(p) >= equal(m) - 1e-12, p
    # 3/8 is sharp, and between 3/8 and 5/8 inequality goes either way
    assert miss((0.57, 0.57, 0.0)) > equal(0.38)
    assert miss((1.0, 0.2, 0.0)) < equal(0.4) < miss((0.6, 0.6, 0.0))


def test_per_lineage_rates_ignore_pooled_remeasurements():
    """A key measured twice concatenates two panels; slot i >= K names no lineage."""
    from specmirror.harness.emit_ksweep import per_lineage_rates

    votes = {
        (0, 2, "u_bug:c0"): [True, False],          # one clean measurement
        (0, 2, "u_bug:c1"): [True, False, True, True],  # re-measured: 4 votes at K=2
    }
    rates = per_lineage_rates(votes, 2)
    assert rates == [1.0, 0.0], "only the singly-measured key may contribute"
