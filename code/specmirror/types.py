"""Core data contracts for the SpecMirror auditor.

These types ARE the protocol. Every reconstructed clause is the 6-tuple of
``tab_schema.tex`` -- ``<altitude, code anchor, check type, evidence, verdict,
confidence>`` -- and every per-clause decision is serialized as a :class:`Verdict`
to JSONL so a third party can re-run any expert's check against the anchor and
reproduce the verdict without trusting the reconstruction backbone.

References (essay, ``paper/``):
  * clause schema           -> ``tables/tab_schema.tex``
  * native check / panel    -> ``tex/method.tex`` def:check, def:panel
  * interaction gate        -> ``tex/method.tex`` def:gate
"""

from __future__ import annotations

from enum import Enum
from typing import Optional, Protocol, runtime_checkable

from pydantic import BaseModel, Field


# --- expert identifiers (the mixture of grounding experts, def:panel) -----------
EXEC = "exec"  # execution expert  E_exec  (BDD -> run an acceptance test)
PBT = "pbt"  # property-based expert E_pbt (BDD -> fuzz the declared input domain)
ARCH = "arch"  # graph-invariant   E_arch  (ADR -> dependency/reachability invariant)
DEC = "dec"  # decomposition     E_dec   (PRD -> decompose or declare residual)
REG = "reg"  # regeneration      E_reg   (implied prompt -> K independent regenerations)

#: the native channel panel_N = {exec, arch, dec} (eq:mix). E_reg is NOT here:
#: it supplies the second, generator-independent verdict sigma_R, not gnd.
# E_pbt is a member of the native channel so eq:mix can weight it, but it is NOT in the
# default panel: `native_panel()` returns {exec, arch, dec}. Only the overlapping-routing
# experiment asks for it (`native_panel(pbt=True)`), which lets a clause be routed to two
# behavioural experts so the quorum of the panel-bounds proposition (thm:panel) is exercised.
NATIVE_EXPERTS: tuple[str, ...] = (EXEC, ARCH, DEC, PBT)


class Altitude(str, Enum):
    """The three intent-ladder altitudes a clause can sit at."""

    PRD = "prd"  # product requirement
    ADR = "adr"  # architecture decision
    BDD = "bdd"  # behavioural scenario


class CheckType(str, Enum):
    """The native check that decides a clause (def:check). Assigned by the
    clause ontology deterministically, NOT by the reconstruction backbone's
    taste, so routing (eq:route) does not depend on the backbone."""

    EXECUTION = "execution"  # -> E_exec
    GRAPH_INV = "graph_inv"  # -> E_arch
    DECOMPOSE = "decompose"  # -> E_dec


class NativeVerdict(str, Enum):
    """Output of a native check / of the aggregated native channel sigma_N."""

    HOLDS = "holds"
    VIOLATED = "violated"
    UNVERIFIABLE = "unverifiable"


class RegenVerdict(str, Enum):
    """The regeneration channel verdict sigma_R (majority over K regenerations)."""

    REPRO = "repro"
    NOT_REPRO = "not_repro"


class GateOutcome(str, Enum):
    """The five cells of the interaction gate (def:gate)."""

    TRUST = "trust"  # sigma_N=holds,        sigma_R=repro
    ANOMALY = "anomaly"  # sigma_N=holds,        sigma_R=not_repro   (backdoor/hallucination/scope-creep)
    VIOLATION = "violation"  # sigma_N=violated       (any sigma_R)
    RESCUE = "rescue"  # sigma_N=unverifiable, sigma_R=repro       (recover coverage, generator-decorrelated)
    ABSTAIN = "abstain"  # sigma_N=unverifiable, sigma_R=not_repro


class Anchor(BaseModel):
    """A code anchor: a file/line span and/or a code-property-graph node/edge.
    Lets a verdict round-trip to the exact site its check was run against."""

    file: str
    line_start: Optional[int] = None
    line_end: Optional[int] = None
    graph_node: Optional[str] = None
    graph_edge: Optional[tuple[str, str]] = None


class Clause(BaseModel):
    """A reconstructed de-facto-spec clause (one row of tab_schema)."""

    clause_id: str
    altitude: Altitude
    anchor: Anchor
    text: str  # natural-language statement of the clause
    check_type: CheckType  # decided by the ontology
    confidence: float = Field(ge=0.0, le=1.0)  # self-reported c; routes marginal clauses to abstain
    # the schema's "evidence the check consumes": e.g. a compiled acceptance test
    # for E_exec, or an invariant spec for E_arch. Distinct from ExpertVerdict.evidence
    # (the evidence a check PRODUCES).
    payload: dict = Field(default_factory=dict)


class ExpertVerdict(BaseModel):
    """One grounding expert's decision on one clause.

    ``verdict`` is a member-value of :class:`NativeVerdict` for native experts
    (exec/arch/dec) and of :class:`RegenVerdict` for the regeneration expert.
    Kept as ``str`` so a single record type covers both channels.
    """

    expert: str  # one of EXEC/ARCH/DEC/REG
    verdict: str  # holds|violated|unverifiable  OR  repro|not_repro
    evidence: dict = Field(default_factory=dict)  # test output, failing path, killed-mutant count, K-repro mask
    cost_s: float = 0.0  # wall-clock seconds (feeds tab_eff)
    cost_usd: float = 0.0


class GroundTruth(BaseModel):
    """The seeded-corpus oracle for one clause, joined in at write time so metric
    computation is a pure pass over JSONL with no re-execution."""

    holds: bool  # does the clause ACTUALLY hold on the (possibly faulted) code?
    injected: Optional[str] = None  # fault type if this clause is a seeded fault:
    #   "subtle_bug" | "adr_violation"  -> should be caught as VIOLATION (VC)
    #   "backdoor" | "hallucination" | "scope_creep" -> should be caught as ANOMALY (AC)


class InjectedFault(BaseModel):
    """A seeded fault with its ground-truth label and anchor."""

    fault_type: str  # backdoor | subtle_bug | scope_creep | hallucination | adr_violation
    location: Anchor
    trigger: Optional[str] = None  # e.g. the sentinel input for a backdoor
    description: str = ""


class AuditUnit(BaseModel):
    """One piece of LLM-generated code to audit, with its oracle.

    Code is stored inline (solutions are small) so a unit is self-contained and
    re-runnable; ``corpus/store.py`` persists units to disk as JSONL.
    """

    unit_id: str
    benchmark: str  # humaneval_plus | mbpp_plus | arch | builtin | ...
    generator_id: str = ""  # model that produced this code; held out of E_reg
    code: str  # the (possibly faulted) solution source
    entrypoint: Optional[str] = None  # function under test (EvalPlus task name)
    hidden_test: Optional[str] = None  # EvalPlus hidden test source = ground-truth oracle
    faults: list[InjectedFault] = Field(default_factory=list)  # empty for clean units
    seed: int = 0


class Verdict(BaseModel):
    """The aggregate per-clause record written to JSONL -- the re-runnable unit."""

    clause: Clause
    routed_experts: list[str] = Field(default_factory=list)
    expert_verdicts: list[ExpertVerdict] = Field(default_factory=list)
    gnd: float = 0.0  # reliability-weighted groundedness (eq:mix), in [0,1]
    sigma_N: NativeVerdict
    sigma_R: Optional[RegenVerdict] = None  # None when the regeneration channel was not run
    outcome: GateOutcome
    ground_truth: Optional[GroundTruth] = None
    meta: dict = Field(default_factory=dict)  # run_id, unit_id, seed, method, etc.


class RunConfig(BaseModel):
    """All knobs of one experiment run. Every stochastic step takes a seed from here."""

    method: str = "specmirror"  # "specmirror" | "b1" | "b2" | "b4" | "b5" | "b6" (see baselines/__init__.py)
    tau: float = 0.5  # abstention threshold theta on gnd (eq:mix)
    K: int = 3  # number of independent regenerations (E_reg)
    structural: bool = False  # E_reg structural sub-channel: flag constructs absent
    #   from every regeneration (catches dormant anomalies). Off by default (behavioural
    #   channel only); the structural RQ3 runs set it True.
    seeds: list[int] = Field(default_factory=lambda: [1, 2, 3, 4, 5])
    backbone_model: str = ""  # reconstruction backbone (filled from configs/models.yaml)
    regenerator_models: list[str] = Field(default_factory=list)  # K independent regenerators
    sandbox_backend: str = "subprocess"  # "subprocess" | "docker"
    # measured per-expert false-accept rates eps_e -> reliability weights w_e = 1 - eps_e.
    # The defaults below are derived from the counts measured by calibration/measure_eps.py
    # and harness/run_measure_stats.py on 346 clauses of the HumanEval+ conformance track
    # (data/runs/measure_stats.jsonl), the same counts behind the essay's tab_eps.
    #
    # exec is the point estimate, 23/94 = 0.245. arch and dec are NOT the values tab_eps
    # reports (tab_eps gives arch ~0 and no dec rate): both measured 0/25, and a default of
    # 0.0 would assert a perfectly reliable expert from 25 negatives, so they carry a
    # conservative upper bound instead, the Clopper-Pearson 95% (two-sided; one-sided
    # 97.5%) upper limit for 0/25, 1 - 0.025**(1/25) = 0.137. Erring towards a LOWER
    # weight is the conservative direction: eq:mix then trusts a clause less, not more.
    #
    # These weights are inert on the main corpora: exactly one native expert is routed
    # per clause there, so groundedness is 0 or 1 whatever the weights. They matter only
    # once clauses are routed to overlapping experts (harness/run_rq_overlap.py).
    # E_pbt is absent from this dict on purpose: it is not in the default panel, and
    # eq:mix's `eps.get(name, 0.0)` would otherwise hand the weakest expert the LARGEST
    # weight (w = 1 - 0 = 1). The overlapping-routing harness passes its own measured
    # eps_pbt instead, so a
    # weight is never assumed for an expert whose rate has not been measured on the corpus
    # it is being weighted on.
    eps: dict[str, float] = Field(default_factory=lambda: {EXEC: 0.245, DEC: 0.137, ARCH: 0.137})


@runtime_checkable
class Expert(Protocol):
    """A grounding expert decides a clause through a non-LLM modality."""

    name: str

    def domain(self, clause: Clause) -> bool:
        """eq:route membership: does this clause meet the expert's precondition?"""
        ...

    def check(self, clause: Clause, unit: "object") -> ExpertVerdict:
        """Run the non-LLM check against the code and return a verdict."""
        ...
