"""The interaction gate (def:gate / eq:decide of ``paper/tex/method.tex``).

Reads the *interaction* of the native verdict sigma_N and the regeneration
verdict sigma_R and emits one of five outcomes:

    sigma_N \\ sigma_R |  repro      |  not_repro
    ------------------+-------------+------------
    holds             |  TRUST      |  ANOMALY
    violated          |  VIOLATION  |  VIOLATION
    unverifiable      |  RESCUE     |  ABSTAIN

The ANOMALY cell <holds, not_repro> is the check the forward direction cannot
make: a behaviour the code grounds but no independent regeneration reproduces
(a backdoor, hallucination, or scope creep). The RESCUE cell recovers coverage
a native-only auditor would surrender, at the same generator-decorrelated
standard of trust.
"""

from __future__ import annotations

from typing import Optional

from specmirror.types import GateOutcome, NativeVerdict, RegenVerdict


def decide(sigma_N: NativeVerdict, sigma_R: Optional[RegenVerdict] = None) -> GateOutcome:
    """Apply the interaction gate to one clause's two channel verdicts.

    When ``sigma_R is None`` the regeneration channel was not run (the
    native-only auditor used for the RQ1 ablation, OR the channel is silent because the
    clause lies outside its competence domain): either way there is no regeneration
    opinion, so a grounded clause is trusted, a failing clause is a violation, and an
    undecided clause is abstained. Reading that silence as `not_repro` would raise
    anomalies on conforming code.
    """
    if sigma_N == NativeVerdict.VIOLATED:
        # the violated row is independent of sigma_R
        return GateOutcome.VIOLATION

    if sigma_R is None:
        # native-only channel: holds -> trust, unverifiable -> abstain
        return GateOutcome.TRUST if sigma_N == NativeVerdict.HOLDS else GateOutcome.ABSTAIN

    if sigma_N == NativeVerdict.HOLDS:
        return (
            GateOutcome.TRUST
            if sigma_R == RegenVerdict.REPRO
            else GateOutcome.ANOMALY
        )

    # sigma_N == UNVERIFIABLE
    return (
        GateOutcome.RESCUE
        if sigma_R == RegenVerdict.REPRO
        else GateOutcome.ABSTAIN
    )
