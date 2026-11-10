"""A steelman LLM layering judge -- the fair baseline for the graph-invariant claim.

B1 (terse holds/violated) is a weak judge; to avoid a strawman this judge gives the LLM the
invariant explicitly and asks it to reason step by step about reachability. If even
this careful judge cannot decide the global property on a dense call graph, the
graph-invariant expert's advantage is real, not an artefact of a lazy prompt.
"""

from __future__ import annotations

from specmirror.llm.backbone import Backbone
from specmirror.types import NativeVerdict

_SYSTEM = (
    "You are a senior software architect. You verify module layering by reasoning "
    "carefully about the call graph implied by the source."
)


def _prompt(code: str, src: str, dst: str, via: str) -> str:
    return (
        f"RULE: every call path from `{src}` to `{dst}` must pass through `{via}`. "
        f"A VIOLATION exists if and only if `{src}` can reach `{dst}` through some chain "
        f"of function calls that never calls `{via}`.\n"
        "Method: list the direct call edges, conceptually remove `" + via + "`, then "
        f"decide whether `{dst}` is still reachable from `{src}`. Reason step by step, "
        "then end with EXACTLY one line:\n"
        "VERDICT: VIOLATED   (a bypass path exists)\n"
        "VERDICT: CLEAN      (every path goes through " + via + ")\n\n"
        f"```python\n{code}\n```"
    )


class CarefulArchJudge:
    """Reason-step-by-step LLM judge for a ``required_layering`` invariant."""

    name = "arch_judge"

    def __init__(self, backbone: Backbone):
        self.backbone = backbone

    def judge(self, code: str, src: str, dst: str, via: str) -> NativeVerdict:
        out = self.backbone.complete(_prompt(code, src, dst, via), system=_SYSTEM, temperature=0.0, seed=0)
        tail = out.strip().upper().rsplit("VERDICT", 1)[-1]
        return NativeVerdict.VIOLATED if "VIOLATED" in tail else NativeVerdict.HOLDS


def _layer_prompt(order: list[str], edges: list[tuple[str, str]]) -> str:
    chain = " > ".join(order)  # highest -> lowest
    listing = "\n".join(f"  {s} -> {d}" for s, d in edges)
    return (
        f"A package is organised in layers, highest to lowest: {chain}.\n"
        "RULE: a module may import only its OWN or a LOWER layer. A module's layer is the second "
        "dotted component of its name (e.g. `pkg.domain.x` is in layer `domain`). A VIOLATION exists "
        "iff some module can reach a HIGHER-layer module through a chain of the imports below "
        "(directly or transitively).\n"
        "Method: assign each module its layer, then follow the import chains and check whether any "
        "lower layer reaches a higher one. Reason step by step, then end with EXACTLY one line:\n"
        "VERDICT: VIOLATED   (a lower layer reaches a higher one)\n"
        "VERDICT: CLEAN      (every import stays within or below its layer)\n\n"
        f"IMPORTS ({len(edges)} edges):\n{listing}"
    )


class LayeringJudge:
    """Steelman LLM judge for a real import-linter ``layers`` contract: given the layer order and the
    raw import edges (module names carry their layer), decide whether any lower layer reaches a higher
    one. The fair baseline for E_arch's transitive-reachability check on a real package graph."""

    name = "layering_judge"

    def __init__(self, backbone: Backbone):
        self.backbone = backbone

    def judge(self, order: list[str], edges: list[tuple[str, str]]) -> NativeVerdict:
        out = self.backbone.complete(_layer_prompt(order, edges), system=_SYSTEM, temperature=0.0, seed=0)
        tail = out.strip().upper().rsplit("VERDICT", 1)[-1]
        return NativeVerdict.VIOLATED if "VIOLATED" in tail else NativeVerdict.HOLDS
