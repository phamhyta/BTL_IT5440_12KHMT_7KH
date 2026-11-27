"""Baselines, all sharing the harness (same clauses + units in, Verdicts out).

Module -> essay ID: b1_llm_match = B1, b2_generate_then_review = B2,
b5_spec_lift = B3, b6_req_conformance = B4; b4_fidelity_probes is the
execution-only SpecMirror variant (method key ``b4``), not an essay baseline.
"""

from specmirror.baselines.b1_llm_match import B1LLMMatch
from specmirror.baselines.b2_generate_then_review import B2GenerateThenReview
from specmirror.baselines.b4_fidelity_probes import B4FidelityProbes
from specmirror.baselines.backdoor_defense import LLMInspectDefense

__all__ = ["B1LLMMatch", "B2GenerateThenReview", "B4FidelityProbes", "LLMInspectDefense"]
