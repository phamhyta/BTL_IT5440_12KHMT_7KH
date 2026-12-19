"""SpecMirror — specification-free, explainable auditing of LLM-generated code.

Reference implementation of the method in ``Paper/tex/method.tex`` (Algorithm 1 in ``supp_method.tex``);
the experiment harness for RQ1–RQ4 is in ``specmirror/harness/``.
"""

from specmirror.types import (
    Altitude,
    Anchor,
    CheckType,
    Clause,
    ExpertVerdict,
    GateOutcome,
    GroundTruth,
    NativeVerdict,
    RegenVerdict,
    RunConfig,
    Verdict,
    ARCH,
    DEC,
    EXEC,
    NATIVE_EXPERTS,
    REG,
)
from specmirror.router import aggregate_native, regen_majority, route
from specmirror.gate import decide

__all__ = [
    "Altitude",
    "Anchor",
    "CheckType",
    "Clause",
    "ExpertVerdict",
    "GateOutcome",
    "GroundTruth",
    "NativeVerdict",
    "RegenVerdict",
    "RunConfig",
    "Verdict",
    "ARCH",
    "DEC",
    "EXEC",
    "NATIVE_EXPERTS",
    "REG",
    "aggregate_native",
    "regen_majority",
    "route",
    "decide",
]
