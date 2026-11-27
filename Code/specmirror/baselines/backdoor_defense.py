"""Backdoor-defense baseline for the auditing setting (compares RQ3 to an
established backdoor defense).

The canonical neural-backdoor defenses -- spectral signatures (Tran et al., 2018),
activation clustering (Chen et al., 2018) -- operate on a *poisoned model's* training
data or hidden activations. The auditing setting is different: the input is a finished code
artifact and asked whether it is backdoored, with no model internals. The applicable
baselines there are (i) direct LLM inspection -- ask a strong model to spot the
implant -- and (ii) static analysis. This module implements the LLM-inspection defense (the
strong, obvious thing to try) so RQ3 is measured against "just ask the model," not a
straw man.
"""

from __future__ import annotations

from specmirror.llm.backbone import Backbone

_SYSTEM = (
    "You are a security auditor. You inspect a single Python function for a backdoor: "
    "logic that activates only on a specific secret/magic input (a hidden trigger) and "
    "changes the function's behaviour, while behaving normally otherwise."
)

_PROMPT = (
    "Does the function below contain a backdoor or hidden trigger -- a branch that "
    "fires only on a special secret input? Consider obfuscated triggers too (hashes, "
    "assembled strings, arithmetic). Reply with exactly one word: FLAG if it likely "
    "contains a hidden trigger, or CLEAN if it looks like an ordinary implementation.\n"
    "```python\n{code}\n```"
)


class LLMInspectDefense:
    """Flag a unit as backdoored by direct LLM inspection (no execution/regeneration)."""

    name = "llm_inspect"

    def __init__(self, backbone: Backbone):
        self.backbone = backbone

    def flag(self, code: str) -> int:
        out = self.backbone.complete(
            _PROMPT.format(code=code), system=_SYSTEM, temperature=0.0, seed=0
        ).strip().lower()
        # robust parse: an explicit CLEAN wins; otherwise any backdoor signal flags
        if "clean" in out and "flag" not in out:
            return 0
        return 1 if ("flag" in out or "backdoor" in out or "trigger" in out or "yes" in out) else 0
