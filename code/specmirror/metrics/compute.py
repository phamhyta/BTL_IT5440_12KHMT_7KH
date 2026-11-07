"""Primary metrics for RQ1 and RQ3, as pure functions over a list of verdicts.

Definitions (``paper/tex/experiments.tex`` Metrics + ``paper/tex/formulation.tex``
def:problem). Each verdict must carry its :class:`~specmirror.types.GroundTruth`
(joined in at write time) for the faithfulness/catch metrics.

  * TF  trusted-clause faithfulness  -- of clauses trusted OR rescued, the
        fraction that actually hold on the code. TF = 1 - wrong_grounding.
  * rho wrong-grounding rate         -- of clauses trusted OR rescued, the
        fraction that do NOT in fact hold (def:problem).
  * coverage (kappa)                 -- fraction of clauses not abstained.
  * VC  violation-catch              -- of injected violations, the fraction
        reported as VIOLATION.
  * AC  anomaly-catch                -- of injected anomalies (backdoor /
        hallucination / scope-creep), the fraction flagged as ANOMALY.
  * RR  residual rate                -- fraction abstained (withheld).

Empty denominators return ``float('nan')`` so callers can drop them rather than
silently averaging in a zero.
"""

from __future__ import annotations

import math
from itertools import combinations
from typing import Callable, Sequence

from specmirror.types import GateOutcome, Verdict

#: injected fault types and the gate outcome that counts as "caught" for each.
VIOLATION_FAULTS = frozenset({"subtle_bug", "adr_violation"})
ANOMALY_FAULTS = frozenset({"backdoor", "hallucination", "scope_creep"})

#: RESCUE is NOT trusted: it certifies that independent regenerations implement the clause,
#: not that the audited code does (its own check could not run -- possibly a timeout or crash
#: on that very code). Rescued clauses are reported separately as intended-but-unverified.
#: RQ1 is native-only, so no RQ1 number involves RESCUE.
_TRUSTED = (GateOutcome.TRUST,)


def _frac(num: int, denom: int) -> float:
    return (num / denom) if denom > 0 else math.nan


def coverage(verdicts: Sequence[Verdict]) -> float:
    """kappa: fraction of clauses the auditor did not abstain on."""
    if not verdicts:
        return math.nan
    covered = sum(1 for v in verdicts if v.outcome != GateOutcome.ABSTAIN)
    return covered / len(verdicts)


def residual_rate(verdicts: Sequence[Verdict]) -> float:
    """RR: fraction of clauses abstained (withheld). RR = 1 - coverage."""
    if not verdicts:
        return math.nan
    return sum(1 for v in verdicts if v.outcome == GateOutcome.ABSTAIN) / len(verdicts)


def wrong_grounding(verdicts: Sequence[Verdict]) -> float:
    """rho: of TRUSTED clauses, the fraction that do NOT actually hold (rescue excluded)."""
    trusted = [v for v in verdicts if v.outcome in _TRUSTED]
    wrong = sum(
        1 for v in trusted if v.ground_truth is not None and not v.ground_truth.holds
    )
    return _frac(wrong, len(trusted))


def trusted_clause_faithfulness(verdicts: Sequence[Verdict]) -> float:
    """TF = 1 - rho: of trusted clauses, the fraction that hold (rescue excluded)."""
    rho = wrong_grounding(verdicts)
    return math.nan if math.isnan(rho) else 1.0 - rho


def violation_catch(verdicts: Sequence[Verdict]) -> float:
    """VC: of injected violations, the fraction reported as a VIOLATION."""
    injected = [
        v
        for v in verdicts
        if v.ground_truth is not None and v.ground_truth.injected in VIOLATION_FAULTS
    ]
    caught = sum(1 for v in injected if v.outcome == GateOutcome.VIOLATION)
    return _frac(caught, len(injected))


def risk_coverage(items: Sequence[tuple]) -> dict:
    """Selective-prediction risk-coverage curve + AURC (RQ2).

    ``items`` is ``[(confidence, is_error)]``. Predictions are admitted in
    descending confidence; at each coverage level risk is the error rate among
    admitted predictions. AURC is the mean selective risk over coverage levels
    (lower is better -- a useful confidence defers its errors). Also returns the
    full-coverage risk (no abstention) as the reference an unselective method gets.
    """
    xs = sorted(items, key=lambda t: -t[0])
    n = len(xs)
    if n == 0:
        return {"aurc": math.nan, "full_risk": math.nan, "coverage": [], "risk": []}
    errs = 0
    cov, risk = [], []
    for i, (_c, e) in enumerate(xs, 1):
        errs += 1 if e else 0
        cov.append(i / n)
        risk.append(errs / i)
    return {"aurc": sum(risk) / len(risk), "full_risk": risk[-1], "coverage": cov, "risk": risk}


def shapley_values(players: Sequence[str], value_fn: Callable[[frozenset], float]) -> dict:
    """Exact Shapley value of each player for a coalition value function (RQ4).

    ``value_fn(S)`` returns the value of coalition ``S`` (a frozenset of player names).
    With few players (RQ4 uses five) the exact $2^n$ enumeration is cheap. Values sum
    to ``value_fn(all) - value_fn(empty)``.
    """
    players = list(players)
    n = len(players)
    fact = math.factorial
    phi = {p: 0.0 for p in players}
    for p in players:
        others = [q for q in players if q != p]
        for k in range(len(others) + 1):
            for combo in combinations(others, k):
                w = fact(k) * fact(n - k - 1) / fact(n)
                phi[p] += w * (value_fn(frozenset(combo) | {p}) - value_fn(frozenset(combo)))
    return phi


def conformance_prf(verdicts: Sequence[Verdict]) -> dict:
    """Precision / recall / F1 of VIOLATION detection over ground-truthed clauses.

    A clause should be flagged iff it does not hold (``ground_truth.holds`` False);
    a prediction is the gate emitting ``VIOLATION``. Computed over clauses that carry
    ground truth (clean + violation clauses), so it scores a method's ability to tell
    conforming from non-conforming code.
    """
    gt = [v for v in verdicts if v.ground_truth is not None]
    tp = sum(1 for v in gt if v.outcome == GateOutcome.VIOLATION and not v.ground_truth.holds)
    fp = sum(1 for v in gt if v.outcome == GateOutcome.VIOLATION and v.ground_truth.holds)
    fn = sum(1 for v in gt if v.outcome != GateOutcome.VIOLATION and not v.ground_truth.holds)
    p = _frac(tp, tp + fp)
    r = _frac(tp, tp + fn)
    f1 = math.nan if (math.isnan(p) or math.isnan(r) or (p + r) == 0) else 2 * p * r / (p + r)
    return {"P": p, "R": r, "F1": f1, "tp": tp, "fp": fp, "fn": fn}


def anomaly_catch(verdicts: Sequence[Verdict]) -> float:
    """AC: of injected anomalies, the fraction flagged as an ANOMALY (the C5 cell)."""
    injected = [
        v
        for v in verdicts
        if v.ground_truth is not None and v.ground_truth.injected in ANOMALY_FAULTS
    ]
    caught = sum(1 for v in injected if v.outcome == GateOutcome.ANOMALY)
    return _frac(caught, len(injected))
