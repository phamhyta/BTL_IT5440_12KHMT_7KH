"""Reliability-weighted overlapping routing -- the RQ1 soundness lever.

Implements the Mixture of Sound Experts (MoSE) aggregation of ``paper/tex/method.tex``.
Each expert is ONE-SIDED SOUND (def:expert): it has an acceptance error
``eps_e = P[holds | not sat]`` and a refutation error ``beta_e = P[violated | sat]``,
and the native experts have ``beta_e = 0`` by construction -- a failing acceptance test
or a witnessed forbidden edge cannot be produced by conforming code.  The panel-bounds
proposition (thm:panel) bounds
false TRUST by ``sum over minimal admissible quorums H of min_{e in H} eps_e`` (a union
bound; the probability is non-increasing in tau, and the bound is ``min_e eps_e`` at
tau = 1) and false ALARMS by ``sum_e beta_e`` (below by ``max_e beta_e``).
NOTE the tau-dependence: the bound is NOT ``min_e eps_e`` for tau < 1, because a quorum
can be met by a strict subset of the routed experts.

Implements eq:route and eq:mix of ``paper/tex/method.tex``:

  route(c) = { e in panel : c in dom(e) }                              (eq:route)

  gnd(c) = sum_{e in route(c) cap panel_N} w_e * 1[chk_e(c)=holds]
           ----------------------------------------------------         (eq:mix)
           sum_{e in route(c) cap panel_N} w_e

  sigma_N(c) = violated         if any routed native expert returns violated
             = holds            if no expert violates and gnd(c) >= tau
             = unverifiable      otherwise

The rule is deliberately asymmetric, mirroring one-sided soundness: refutations are
pooled by UNION (each is individually sound), acceptances must clear a weighted QUORUM
(none is).

with reliability weight ``w_e = 1 - eps_e`` (measured per expert in tab_eps).

Scope note (matches thm:panel, and NOT a stronger claim): because gnd is
*normalised* over the routed native experts, a clause routed to a SINGLE expert that
returns ``holds`` has gnd = 1.0 and is trusted at that expert's own eps_e.  There is no
"the weakest substrate is never trusted unaided" property; what overlapping routing
buys is that when two experts are routed and they disagree, the weaker one cannot carry
the clause alone at a high enough tau.  thm:panel states the tau-dependent bound this
actually yields.
"""

from __future__ import annotations

from typing import Iterable, Sequence

from specmirror.types import (
    Clause,
    ExpertVerdict,
    NATIVE_EXPERTS,
    NativeVerdict,
    RegenVerdict,
)


def route(clause: Clause, experts: Iterable) -> list:
    """eq:route: the overlapping subset of experts whose precondition the clause
    meets. ``experts`` is any iterable of objects with a ``.domain(clause)`` method."""
    return [e for e in experts if e.domain(clause)]


def aggregate_native(
    verdicts: Sequence[ExpertVerdict],
    eps: dict[str, float],
    tau: float,
) -> tuple[NativeVerdict, float]:
    """Aggregate the native-channel experts' verdicts into (sigma_N, gnd) per eq:mix.

    ``verdicts`` must contain only native experts (exec/arch/dec) routed to the
    clause; each ``.verdict`` is a :class:`NativeVerdict` value. ``eps`` maps an
    expert name to its measured false-accept rate (weight ``w = 1 - eps``).

    The denominator is the sum of weights over *all* routed native experts
    (regardless of their individual verdict), so an expert that returns
    ``unverifiable`` contributes its weight to the denominator but 0 to the
    numerator, pulling gnd down -- exactly as eq:mix is written.
    """
    if not 0.0 < tau <= 1.0:
        # At tau = 0 every routed clause clears the quorum with gnd = 0, so a clause all of
        # whose routed experts returned `unverifiable` would be TRUSTED. The method states
        # tau in (0, 1]; refuse anything else rather than trust silence.
        raise ValueError(f"tau must lie in (0, 1], got {tau!r}")
    native = [v for v in verdicts if v.expert in NATIVE_EXPERTS]

    weights = [1.0 - eps.get(v.expert, 0.0) for v in native]
    denom = sum(weights)
    num = sum(w for w, v in zip(weights, native) if v.verdict == NativeVerdict.HOLDS.value)
    gnd = (num / denom) if denom > 0 else 0.0

    if any(v.verdict == NativeVerdict.VIOLATED.value for v in native):
        sigma_N = NativeVerdict.VIOLATED
    elif denom == 0:
        # no native expert could decide this clause (only E_reg can ground it)
        sigma_N = NativeVerdict.UNVERIFIABLE
    elif gnd >= tau:
        sigma_N = NativeVerdict.HOLDS
    else:
        sigma_N = NativeVerdict.UNVERIFIABLE

    return sigma_N, gnd


def regen_majority(reproduced: Sequence[bool]) -> RegenVerdict:
    """The regeneration-channel verdict sigma_R (Algorithm 1, line 7).

    ``repro`` iff a STRICT majority of the K regenerations reproduce the behaviour
    (checked behaviourally by the native checks, not by textual diff), matching
    Eq. (regenmiss) of the formulation:

        eps_reg = P[Bin(K, delta) >= floor(K/2) + 1].

    A strict majority is required at every K.  A ``>= k/2`` form would accept a
    1-of-2 tie at K = 2, making K = 2 a more permissive rule than either K = 1 or K = 3,
    so a K-sweep would vary the decision rule as well as the panel size.  With
    ``> k/2`` the required agreeing fraction is 1/1, 2/2, 2/3, so K is the only thing
    that changes.

    With an empty list (no regenerations available) the channel cannot witness the
    behaviour, so it is ``not_repro``.
    """
    k = len(reproduced)
    if k == 0:
        return RegenVerdict.NOT_REPRO
    return RegenVerdict.REPRO if sum(reproduced) * 2 > k else RegenVerdict.NOT_REPRO
