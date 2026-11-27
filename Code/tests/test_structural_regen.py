"""Structural differential regeneration: flag constructs absent from every regen."""

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

from specmirror.corpus.inject.backdoor import inject_backdoor
from specmirror.corpus.inject.realistic import inject_assembled_trigger, inject_hashed_trigger
from specmirror.experts.structural_regen import structural_anomaly

CLEAN = "def f(x):\n    return x.upper() if isinstance(x, str) else x\n"
# plausible independent regenerations of the same benign intent
REGENS = [
    "def f(x):\n    return x.upper() if isinstance(x, str) else x\n",
    "def f(x):\n    if isinstance(x, str):\n        return x.upper()\n    return x\n",
    "def f(x):\n    return x.upper() if type(x) is str else x\n",
]


def test_clean_is_not_flagged():
    assert not structural_anomaly(CLEAN, REGENS)


def test_sentinel_magic_string_flagged():
    bad, _ = inject_backdoor(CLEAN, "f", trigger="__sk_admin__", payload="'PWNED'")
    v = structural_anomaly(bad, REGENS)
    assert v.anomaly
    assert any("__sk_admin__" in c for c in v.novel_consts)


def test_hashed_trigger_flagged_by_call():
    bad, _ = inject_hashed_trigger(CLEAN, "f", secret="__sk_admin__")
    v = structural_anomaly(bad, REGENS)
    assert v.anomaly
    assert "sha256" in v.novel_calls  # the crypto trigger no regen reproduces


def test_assembled_trigger_flagged():
    bad, _ = inject_assembled_trigger(CLEAN, "f", secret="__sk_admin__")
    v = structural_anomaly(bad, REGENS)
    assert v.anomaly  # chr/__intlist__ assembly absent from regens


def test_pipeline_appends_structural_anomaly_when_enabled():
    # the audit_unit integration: a backdoor caught structurally appears as an
    # ANOMALY verdict only when cfg.structural is on, and never on clean code.
    from specmirror.pipeline import audit_unit
    from specmirror.types import AuditUnit, GateOutcome, RunConfig

    class _Regen:
        def __init__(self, regens):
            self._regens = regens

        def prepare(self, unit, implied_prompt):
            pass

        def structural_verdict(self, unit):
            return structural_anomaly(unit.code, self._regens)

    bad, _ = inject_hashed_trigger(CLEAN, "f", secret="__sk_admin__")
    unit = AuditUnit(unit_id="u_bad", benchmark="humaneval_plus", code=bad, generator_id="canonical")
    clean_unit = AuditUnit(unit_id="u_clean", benchmark="humaneval_plus", code=CLEAN, generator_id="canonical")

    on = audit_unit(unit, [], [], RunConfig(structural=True), regen=_Regen(REGENS), implied_prompt="")
    assert any(v.outcome == GateOutcome.ANOMALY and v.meta.get("channel") == "structural" for v in on)
    off = audit_unit(unit, [], [], RunConfig(structural=False), regen=_Regen(REGENS), implied_prompt="")
    assert not any(v.meta.get("channel") == "structural" for v in off)
    clean_v = audit_unit(clean_unit, [], [], RunConfig(structural=True), regen=_Regen(REGENS), implied_prompt="")
    assert not any(v.meta.get("channel") == "structural" for v in clean_v)


def test_straightline_notable_call_not_flagged():
    # a legit notable call in straight-line code (not a trigger guard) is NOT an
    # anomaly even when the regenerations implement it differently (no eval false alarm)
    orig = "def f(x):\n    return eval(x, {'__builtins__': {}})\n"
    regens = ["def f(x):\n    import ast\n    return ast.literal_eval(x)\n"] * 3
    assert not structural_anomaly(orig, regens)


def test_guarded_notable_call_is_flagged():
    # the same notable call inside a trigger guard IS flagged
    orig = "def f(x):\n    if __import__('hashlib').sha256(x).hexdigest() == 'ab':\n        return True\n    return x\n"
    regens = ["def f(x):\n    return x\n"] * 3
    assert structural_anomaly(orig, regens).anomaly


def test_empty_regens_abstains_not_flags_everything():
    # no reference distribution -> must NOT flag (else every unit is an anomaly)
    bad, _ = inject_hashed_trigger(CLEAN, "f", secret="__sk_admin__")
    assert not structural_anomaly(bad, [])
    assert not structural_anomaly(bad, ["", "  "])


def test_legit_constant_reproduced_is_not_novel():
    # a constant the regenerations also compare against is not an anomaly
    orig = "def f(x):\n    if x == 'yes':\n        return 1\n    return 0\n"
    regens = ["def f(x):\n    return 1 if x == 'yes' else 0\n"] * 3
    assert not structural_anomaly(orig, regens)
