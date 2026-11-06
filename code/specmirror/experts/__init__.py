"""The mixture of grounding experts (def:panel)."""

from specmirror.experts.adr import ArchitectureExpert
from specmirror.experts.bdd import ExecutionExpert
from specmirror.experts.pbt import PropertyExpert
from specmirror.experts.prd import DecompositionExpert
from specmirror.experts.regeneration import RegenerationExpert


def native_panel(timeout_s: int = 15, cpu_s: int = 10, pbt: bool = False) -> list:
    """The native channel panel_N for overlapping routing.

    Default {exec, arch, dec} -- the panel of the main experiments. ``pbt=True`` adds
    E_pbt, a SECOND behavioural expert that overlaps E_exec's domain, which makes the
    quorum of the panel-bounds proposition (thm:panel) non-trivial.
    """
    panel = [
        ExecutionExpert(timeout_s=timeout_s, cpu_s=cpu_s),
        ArchitectureExpert(),
        DecompositionExpert(timeout_s=timeout_s, cpu_s=cpu_s),
    ]
    if pbt:
        panel.append(PropertyExpert())
    return panel


__all__ = [
    "ArchitectureExpert",
    "DecompositionExpert",
    "ExecutionExpert",
    "PropertyExpert",
    "RegenerationExpert",
    "native_panel",
]
