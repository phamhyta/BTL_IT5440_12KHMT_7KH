"""E_pbt -- a second behavioural grounding expert, so a clause can be routed to two.

Why this exists. Exactly one native expert is routed per clause on the main corpora,
so the quorum of the panel-bounds proposition (thm:panel) is never exercised: parts (a) and (b)
collapse to that single expert's own eps and beta, and only (b)'s union bound does any work.
A second expert that is in-domain for the SAME clauses makes the quorum real and gives
tau something to trade off.

What it checks, and why that is refutation-sound. The clause's acceptance test pins
behaviour on the handful of concrete inputs the backbone chose. This expert instead fuzzes
the function's DECLARED input domain with Hypothesis and refutes only on an unexpected
exception -- a crash on an input the signature admits. That is positive evidence against
any clause asserting the function is defined on its declared domain, which is why the
verdict is VIOLATED only for an unexpected exception and UNVERIFIABLE otherwise.

Three deliberate conservatisms, because an unsound expert here would manufacture beta:
  * Only signatures whose annotations map to a Hypothesis strategy are in domain; anything
    else abstains rather than guessing a generator.
  * Exceptions a well-behaved function may legitimately raise on a hostile input
    (ValueError, TypeError, KeyError, IndexError, ZeroDivisionError, OverflowError,
    AssertionError, StopIteration) are NOT refutations. Only an exception outside that set
    -- RecursionError, AttributeError, NameError, and the like -- counts.
  * Passing the fuzz is never HOLDS for the clause's own content, only for domain-
    definedness, so it contributes groundedness without ever claiming the clause is true
    on its merits.

E_pbt is registered in NATIVE_EXPERTS so eq:mix can weight it, but it is NOT in the
default panel: ``native_panel()`` returns {exec, arch, dec} unless ``pbt=True``.
"""

from __future__ import annotations

import ast
import json
import textwrap
from typing import Optional

from specmirror.experts.base import GroundingExpert
from specmirror.sandbox.runner import run_pytest
from specmirror.types import PBT, AuditUnit, Clause, ExpertVerdict, NativeVerdict

#: annotation -> Hypothesis strategy. Deliberately small: an unmapped annotation abstains.
_STRATEGY = {
    "int": "st.integers(min_value=-1000, max_value=1000)",
    "float": "st.floats(allow_nan=False, allow_infinity=False, width=32)",
    "bool": "st.booleans()",
    "str": "st.text(max_size=20)",
    "List[int]": "st.lists(st.integers(min_value=-1000, max_value=1000), max_size=8)",
    "List[float]": "st.lists(st.floats(allow_nan=False, allow_infinity=False, width=32), max_size=8)",
    "List[str]": "st.lists(st.text(max_size=8), max_size=8)",
    "list": "st.lists(st.integers(min_value=-1000, max_value=1000), max_size=8)",
}

#: exceptions a correct function may raise on a hostile input: NOT refutations.
_TOLERATED = (
    "ValueError", "TypeError", "KeyError", "IndexError", "ZeroDivisionError",
    "OverflowError", "AssertionError", "StopIteration", "ArithmeticError",
)


def _entry_def(code: str, entry_point: Optional[str]) -> Optional[ast.FunctionDef]:
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return None
    defs = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    if not defs:
        return None
    if entry_point:
        for d in defs:
            if d.name == entry_point:
                return d if isinstance(d, ast.FunctionDef) else None
    return defs[0] if isinstance(defs[0], ast.FunctionDef) else None


def strategies_for(code: str, entry_point: Optional[str] = None) -> Optional[list[str]]:
    """Hypothesis strategies for the entry point's parameters, or None if any is unmapped."""
    fn = _entry_def(code, entry_point)
    if fn is None or not fn.args.args:
        return None
    out = []
    for arg in fn.args.args:
        if arg.annotation is None:
            return None
        try:
            ann = ast.unparse(arg.annotation)
        except Exception:
            return None
        ann = ann.replace("typing.", "").strip()
        if ann not in _STRATEGY:
            return None
        out.append(_STRATEGY[ann])
    return out


def _render(entry_point: str, strategies: list[str], max_examples: int) -> str:
    args = ", ".join(f"a{i}" for i in range(len(strategies)))
    given = ", ".join(strategies)
    return textwrap.dedent(f"""
        import json
        import hypothesis.strategies as st
        from hypothesis import given, settings, HealthCheck
        import solution

        _TOLERATED = {list(_TOLERATED)!r}
        _bad = []

        @given({given})
        @settings(max_examples={max_examples}, deadline=None,
                  suppress_health_check=[HealthCheck.too_slow, HealthCheck.filter_too_much])
        def _fuzz({args}):
            try:
                solution.{entry_point}({args})
            except Exception as e:
                name = type(e).__name__
                # A tolerated exception is what a careful function does with a hostile
                # input, so it is swallowed: not evidence either way. Anything else
                # propagates, which fails the test -- and a FAILURE is the refutation
                # signal. The verdict must not depend on parsing stdout, because pytest
                # only echoes captured output in some report modes.
                if name not in _TOLERATED:
                    _bad.append(name)
                    raise AssertionError("unexpected exception: " + name) from e

        def test_domain_definedness():
            try:
                _fuzz()
            finally:
                print("PBT_BAD=" + json.dumps(sorted(set(_bad))))
    """).strip() + "\n"


class PropertyExpert(GroundingExpert):
    """E_pbt: fuzz the declared input domain; refute only on an unexpected exception."""

    name = PBT

    def __init__(self, timeout_s: int = 20, cpu_s: int = 15, mem_mb: int = 512,
                 max_examples: int = 25):
        self.timeout_s = timeout_s
        self.cpu_s = cpu_s
        self.mem_mb = mem_mb
        self.max_examples = max_examples

    def domain(self, clause: Clause) -> bool:
        """In domain for a behavioural clause whose entry point has typed, mappable args.

        Overlaps E_exec by design -- that overlap is the purpose of this expert -- but is
        narrower: a clause whose signature has an unmapped annotation is not in domain.
        """
        if not clause.payload.get("test_code"):
            return False
        code = clause.payload.get("_unit_code") or ""
        return bool(code) and strategies_for(code, clause.payload.get("entry_point")) is not None

    def check(self, clause: Clause, unit: AuditUnit) -> ExpertVerdict:
        ep = clause.payload.get("entry_point")
        fn = _entry_def(unit.code, ep)
        strategies = strategies_for(unit.code, ep)
        if fn is None or strategies is None:
            return ExpertVerdict(expert=PBT, verdict=NativeVerdict.UNVERIFIABLE.value,
                                 evidence={"reason": "no_mappable_signature"})
        test = _render(fn.name, strategies, self.max_examples)
        r = run_pytest(unit.code, test, timeout_s=self.timeout_s, cpu_s=self.cpu_s,
                       mem_mb=self.mem_mb)
        bad: list[str] = []
        for line in (r.stdout or "").splitlines():
            if line.startswith("PBT_BAD="):
                try:
                    bad = json.loads(line[len("PBT_BAD="):])
                except Exception:
                    bad = []
        # A harness failure is silence, not refutation (def:expert) -- the same guard
        # experts/bdd.py needs for a pytest ERROR. Note `_TOLERATED` includes
        # AssertionError, so the generated test converts an unexpected exception into an
        # AssertionError deliberately: only the rendered test can tell the two apart, and
        # it does so before raising.
        if r.timed_out or r.tests == 0 or r.errors:
            verdict = NativeVerdict.UNVERIFIABLE
        elif r.failures:
            # the only way this test fails is the explicit raise above
            verdict = NativeVerdict.VIOLATED
        elif r.passed:
            verdict = NativeVerdict.HOLDS
        else:
            verdict = NativeVerdict.UNVERIFIABLE
        if verdict is NativeVerdict.VIOLATED and not bad:
            # Best-effort only: Hypothesis's flaky-replay path can abort before the
            # rendered test prints its marker. The verdict already rests on the failure,
            # so a missing name weakens the evidence, never the soundness.
            bad = ["<unexpected exception; name not captured>"]
        return ExpertVerdict(
            expert=PBT, verdict=verdict.value,
            evidence={"unexpected_exceptions": bad, "tests": r.tests, "failures": r.failures,
                      "errors": r.errors, "timed_out": r.timed_out,
                      "max_examples": self.max_examples},
            cost_s=r.duration_s,
        )
