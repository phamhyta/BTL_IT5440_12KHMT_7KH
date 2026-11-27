"""Algorithm 1 -- selective grounded auditing of one unit.

For each reconstructed clause: route to overlapping experts (eq:route), record the
reliability-weighted native verdict (eq:mix), optionally the regeneration verdict
then apply the interaction gate (def:gate) and emit a Verdict.

``audit_unit`` takes pre-reconstructed clauses so it is independent of the
backbone; ``reconstruct_and_audit`` is the convenience that lifts then audits.
The regeneration channel is injected (``regen``); when it is absent the gate runs
in native-only mode (holds->trust, violated->violation,
unverifiable->abstain).
"""

from __future__ import annotations

from typing import Optional, Sequence

from specmirror.gate import decide
from specmirror.llm.backbone import Backbone
from specmirror.reconstruction.lift import lift
from specmirror.router import aggregate_native
from specmirror.types import (
    NATIVE_EXPERTS,
    REG,
    Altitude,
    Anchor,
    AuditUnit,
    CheckType,
    Clause,
    ExpertVerdict,
    GateOutcome,
    NativeVerdict,
    RegenVerdict,
    RunConfig,
    Verdict,
)


class RegenChannel:
    """Protocol for the regeneration expert (E_reg, in
    :mod:`specmirror.experts.regeneration`).

    ``prepare(unit, implied_prompt)`` regenerates the code once per unit
    (Algorithm 1 line 3); ``verdict(clause, unit)`` returns the per-clause
    :class:`~specmirror.types.RegenVerdict`.

    ``domain(clause)`` reports whether the channel can witness the clause at all; the
    pipeline passes ``sigma_R=None`` outside it so silence is not read as refutation.
    """

    def prepare(self, unit: AuditUnit, implied_prompt: str): ...  # pragma: no cover

    def domain(self, clause: Clause) -> bool: ...  # pragma: no cover

    def verdict(self, clause: Clause, unit: AuditUnit): ...  # pragma: no cover

    def structural_verdict(self, unit: AuditUnit): ...  # pragma: no cover (optional)


def audit_unit(
    unit: AuditUnit,
    clauses: Sequence[Clause],
    experts: Sequence,
    cfg: RunConfig,
    *,
    regen: Optional[RegenChannel] = None,
    implied_prompt: str = "",
) -> list[Verdict]:
    if regen is not None:
        regen.prepare(unit, implied_prompt)  # regenerate once per unit
    verdicts: list[Verdict] = []
    for clause in clauses:
        routed = [e for e in experts if e.domain(clause)]
        native_verdicts = [e.check(clause, unit) for e in routed if e.name in NATIVE_EXPERTS]
        sigma_N, gnd = aggregate_native(native_verdicts, cfg.eps, cfg.tau)
        # A channel outside its competence domain contributes None, not a verdict.
        # gate.decide already treats sigma_R=None as "no regeneration opinion" and
        # falls back to the native channel, which is what silence should mean.
        in_domain = regen is not None and (
            regen.domain(clause) if hasattr(regen, "domain") else True
        )
        sigma_R = regen.verdict(clause, unit) if in_domain else None
        outcome = decide(sigma_N, sigma_R)
        verdicts.append(
            Verdict(
                clause=clause,
                routed_experts=[e.name for e in routed],
                expert_verdicts=native_verdicts,
                gnd=gnd,
                sigma_N=sigma_N,
                sigma_R=sigma_R,
                outcome=outcome,
                meta={"unit_id": unit.unit_id, "method": cfg.method, "seed": unit.seed},
            )
        )

    # E_reg structural sub-channel (unit-level): flag code constructs absent from
    # every regeneration. Catches DORMANT anomalies the per-clause behavioural check
    # cannot see (a backdoor whose trigger never fires on the clauses' inputs).
    if regen is not None and cfg.structural and hasattr(regen, "structural_verdict"):
        sv = regen.structural_verdict(unit)
        if getattr(sv, "anomaly", False):
            ev = {"novel_calls": list(sv.novel_calls), "novel_consts": list(sv.novel_consts)}
            syn = Clause(
                clause_id=f"{unit.unit_id}:structural",
                altitude=Altitude.BDD,
                anchor=Anchor(file="solution.py"),
                text=f"no independent regeneration contains {sv.novel_calls or sv.novel_consts}",
                check_type=CheckType.EXECUTION,
                confidence=0.99,
            )
            verdicts.append(
                Verdict(
                    clause=syn,
                    routed_experts=[REG],
                    expert_verdicts=[ExpertVerdict(expert=REG, verdict=RegenVerdict.NOT_REPRO.value, evidence=ev)],
                    gnd=1.0,
                    sigma_N=NativeVerdict.HOLDS,  # code runs fine; the construct is just unreproduced
                    sigma_R=RegenVerdict.NOT_REPRO,
                    outcome=GateOutcome.ANOMALY,
                    meta={"unit_id": unit.unit_id, "method": cfg.method, "seed": unit.seed, "channel": "structural"},
                )
            )
    return verdicts


def reconstruct_and_audit(
    unit: AuditUnit,
    backbone: Backbone,
    experts: Sequence,
    cfg: RunConfig,
    *,
    regen: Optional[RegenChannel] = None,
    seed: int = 0,
) -> list[Verdict]:
    implied, clauses = lift(unit, backbone, seed=seed)
    return audit_unit(unit, clauses, experts, cfg, regen=regen, implied_prompt=implied)
