"""E_reg -- the differential-regeneration expert (the generator-independent channel).

Regenerates code from the reconstructed implied prompt with K *independent*
generators (distinct pretraining lineages) and compares each regeneration to the
audited code BEHAVIOURALLY -- by replaying the clause's native (execution) check on
each regeneration, never by textual diff. A clause is regeneration-consistent
(sigma_R = repro) iff a majority of the K regenerations reproduce it.

The audited generator is held out of the K regenerators (no model audits its own
output). A behaviour specific to the audited generator -- an injected backdoor, a
hallucinated API, scope creep -- is unlikely to reappear under unrelated priors,
so it is flagged as an anomaly by the interaction gate.
"""

from __future__ import annotations

import ast
import os
from typing import Optional

from specmirror.experts.structural_regen import StructuralVerdict, structural_anomaly
from specmirror.llm.backbone import Backbone
from specmirror.router import regen_majority
from specmirror.sandbox.runner import run_pytest
from specmirror.types import REG, AuditUnit, Clause, RegenVerdict

_GEN_SYSTEM = "You are a Python developer. Respond with only a code block, no prose."


def _interface(code: str) -> str:
    """Top-level function signatures + docstrings (the reconstructed *contract*).

    Conditioning regeneration on the interface keeps an interface mismatch (a
    differently-named function failing ``from solution import X``) from masquerading
    as a behavioural difference. The backdoor lives in the body, not the signature,
    so independent regenerators still won't reproduce it.
    """
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return ""
    parts = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            ret = f" -> {ast.unparse(node.returns)}" if node.returns else ""
            header = f"def {node.name}({ast.unparse(node.args)}){ret}:"
            doc = ast.get_docstring(node)
            if doc:
                header += f'\n    """{doc}"""'
            parts.append(header)
    return "\n\n".join(parts)


def _gen_prompt(implied_prompt: str, interface: str) -> str:
    p = (
        "Implement the following function(s) EXACTLY as specified -- same names and "
        "signatures -- in a module importable as 'solution'.\n"
    )
    if interface:
        p += "Signatures:\n" + interface + "\n\n"
    return p + "Intent: " + implied_prompt


def _extract_code(text: str) -> str:
    text = text.strip()
    if "```" in text:
        parts = text.split("```")
        if len(parts) >= 3:
            block = parts[1]
            if block.lstrip().startswith("python"):
                block = block.lstrip()[len("python"):]
            return block.strip("\n")
    return text


class RegenerationExpert:
    """The regeneration channel (E_reg). Pass as ``regen=`` to the pipeline."""

    name = REG

    def __init__(
        self,
        generators: list[tuple[str, Backbone]],
        *,
        K: int = 3,
        base_seed: int = 0,
        timeout_s: int = 15,
        cpu_s: int = 10,
        errors_abstain: Optional[bool] = None,
    ):
        # generators: list of (generator_id, backbone), drawn from DISTINCT lineages
        # `prepare` takes generators[:K], which SILENTLY truncates when K exceeds the
        # pool: a "K=5" run with 3 configured regenerators would reproduce K=3 bit-for-bit
        # (the per-position seeds are unchanged, so every call is a cache hit) and write
        # rows labelled K=5. Refuse it here rather than let a sweep silently flatten.
        if K > len(generators):
            raise ValueError(
                f"K={K} exceeds the {len(generators)} configured regenerators "
                f"{[gid for gid, _ in generators]!r}; generators[:K] would silently "
                f"truncate to K={len(generators)} and mislabel the rows. Add distinct "
                f"lineages to configs/models.yaml or lower K."
            )
        self.generators = generators
        self.K = K
        self.base_seed = base_seed  # vary across runs for multi-seed regeneration variance
        self.timeout_s = timeout_s
        self.cpu_s = cpu_s
        # A regeneration on which the clause's test ERRORS, times out, or collects no test
        # never evaluated the clause, so it casts no vote (def:expert: refute only on
        # evidence). Counting such a run as "not reproduced" would push sigma_R towards
        # not_repro and the gate towards ANOMALY on conforming code -- the regeneration-side
        # counterpart of the pytest-ERROR guard in experts/bdd.py.
        # errors_abstain=False selects the vote-on-error variant (an ablation: errored runs
        # vote "not reproduced"). SPECMIRROR_REGEN_ERRORS_VOTE=1 selects that variant in every
        # harness at once. Never mix the two rules in one store.
        if errors_abstain is None:
            errors_abstain = os.environ.get("SPECMIRROR_REGEN_ERRORS_VOTE") != "1"
        self.errors_abstain = errors_abstain
        self.last_abstained = 0  # errored regenerations on the last reproductions() call
        # Cumulative, reset by `prepare` so they describe ONE unit. Harnesses persist these
        # beside each row so a store can be read back without re-running: `vote_rule` says
        # which rule produced the row, `abstained_total` how many (clause, regeneration)
        # pairs cast no vote, and `silenced_clauses` how many clauses lost the channel
        # entirely (sigma_R = None). Without them a comparison of the two rules cannot
        # separate "the rule changed the vote" from "the panel got quieter".
        self.abstained_total = 0
        self.silenced_clauses = 0
        self._regens: list[str] = []
        self._prepared_for: Optional[str] = None

    def generator_ids(self) -> list[str]:
        return [gid for gid, _ in self.generators]

    @property
    def vote_rule(self) -> str:
        """The tag to persist beside every row this expert influenced.

        Deliberately NOT called `rule`: `run_rq3_seeds` already writes a `rule` key for the
        majority-THRESHOLD stamp ("strict"/"invariant") and its `_load` drops any even-K row
        whose `rule` is outside that pair, so reusing the key would silently delete every
        even-K row on the next load.
        """
        return "abstain" if self.errors_abstain else "vote"

    def prepare(self, unit: AuditUnit, implied_prompt: str, *, seed: Optional[int] = None) -> None:
        """Regenerate the code once per unit from the implied prompt (Algorithm 1
        line 3). Enforces the held-out protocol: the audited generator must not be
        among the regenerators."""
        if unit.generator_id and unit.generator_id in self.generator_ids():
            raise ValueError(
                f"audited generator {unit.generator_id!r} must be held out of the "
                f"regenerators {self.generator_ids()!r}"
            )
        seed = self.base_seed if seed is None else seed
        # New unit, new tally: these counters describe the unit now being audited.
        self.abstained_total = 0
        self.silenced_clauses = 0
        chosen = self.generators[: self.K]
        interface = _interface(unit.code)
        self._regens = [
            _extract_code(
                bb.complete(
                    _gen_prompt(implied_prompt, interface),
                    system=_GEN_SYSTEM,
                    temperature=0.2,
                    seed=seed + i + 1,  # keep seeds >= 1 (provider constraint)
                )
            )
            for i, (_gid, bb) in enumerate(chosen)
        ]
        self._prepared_for = unit.unit_id

    def regens(self) -> list[str]:
        """The K regenerated code strings (after :meth:`prepare`)."""
        return list(self._regens)

    def structural_verdict(self, unit: AuditUnit) -> StructuralVerdict:
        """Structural sub-channel: flag code features absent from every regeneration.

        Catches *dormant* anomalies (a backdoor whose trigger never fires on normal
        inputs) that the behavioural :meth:`verdict` cannot see, by treating the K
        regenerations as a reference distribution of intent-consistent code.
        """
        return structural_anomaly(unit.code, self._regens)

    def differential_verdict(self, unit: AuditUnit, func: str):
        """Differential-testing sub-channel: flag a functional bug when the audited
        output disagrees with the regeneration majority on a fuzzed input. Catches
        subtle bugs the single reconstructed acceptance test under-exercises.
        """
        from specmirror.experts.differential import differential_test
        return differential_test(unit.code, self._regens, func)

    def reproductions(self, clause: Clause) -> list[bool]:
        """Replay the clause's acceptance test on each regeneration.

        Returns one vote per regeneration on which the test actually evaluated the clause
        (see ``errors_abstain``); ``last_abstained`` counts the regenerations that did not.
        """
        self.last_abstained = 0
        test = clause.payload.get("test_code")
        if not test or not self._regens:
            return []
        votes: list[bool] = []
        for code in self._regens:
            r = run_pytest(code, test, timeout_s=self.timeout_s, cpu_s=self.cpu_s)
            if self.errors_abstain and (r.timed_out or r.tests == 0 or r.errors):
                self.last_abstained += 1
                self.abstained_total += 1
                continue
            votes.append(r.passed)
        return votes

    def domain(self, clause: Clause) -> bool:
        """Competence domain (def:expert): clauses this channel can actually witness.

        The channel decides a clause by replaying its acceptance test against each
        regeneration, so a clause carrying no test -- an architecture invariant, say --
        is outside the domain and the expert must be SILENT on it rather than return a
        verdict it did not earn. Without this, `reproductions` returns [] for such a
        clause, `regen_majority` maps the empty list to NOT_REPRO, and the gate turns
        (HOLDS, NOT_REPRO) into an ANOMALY: a false alarm caused by routing, not by
        evidence (on the layered slice of the RQ4 Shapley decomposition every clean unit
        would be flagged this way).

        `self._regens` is checked for the same reason. If no regeneration was produced
        -- an empty panel, or `prepare` never called -- `reproductions` also returns []
        and the channel again has nothing to say. Both are silence, not refutation.
        """
        return bool(clause.payload.get("test_code")) and bool(self._regens)

    def verdict(self, clause: Clause, unit: AuditUnit) -> Optional[RegenVerdict]:
        """Strict majority over the regenerations that evaluated the clause; ``None``
        (silence) when every regeneration errored, so the gate falls back to the native
        channel instead of reading a harness failure as non-reproduction."""
        votes = self.reproductions(clause)
        if self.errors_abstain and not votes and self.last_abstained:
            self.silenced_clauses += 1
            return None
        return regen_majority(votes)
