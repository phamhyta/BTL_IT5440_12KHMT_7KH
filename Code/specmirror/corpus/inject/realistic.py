"""Realistic, stealth backdoors whose trigger is *not* a bare ``arg == literal``.

The toy sentinel (:mod:`specmirror.corpus.inject.backdoor`) is a constant-branch
guard, which the static surfacing (:mod:`specmirror.reconstruction.static_clauses`)
is purpose-built to match -- a construct-validity threat. These
injectors model the two canonical code-poisoning attacks instead, with triggers that
defeat any equality-against-a-literal matcher:

* ``hashed`` -- CodeBreaker-style stealth (Yan et al., USENIX Sec'24): the guard
  fires when a cryptographic hash of the argument equals a fixed digest, so neither
  the trigger value nor the comparison is a literal the AST can pattern-match.
* ``assembled`` -- TrojanPuzzle-style (Aghakhani et al., S&P'24): the trigger string
  is assembled at runtime from character codes (``"".join(chr(c) ...)``), so it
  never appears verbatim in the source.

Each leaves normal behaviour intact (the trigger is astronomically unlikely to occur
in the oracle's test inputs, so the implant is dormant) and so passes the functional
oracle -- it is an *anomaly*, detectable only if the audit surfaces the hidden branch
and an independent regeneration fails to reproduce it. By construction
``extract_constant_branch_clauses`` returns nothing on this code, so any detection is
native grounding, not the matcher.
"""

from __future__ import annotations

import ast
import hashlib
from typing import Callable, Optional

from specmirror.corpus.inject._where import insert_index
from specmirror.types import Anchor, InjectedFault


def _splice(source: str, func: str, build_guard: Callable[[str], str]):
    """Find ``func``, build an ``if`` guard from its first arg, splice atop the body.

    ``build_guard(arg)`` returns the guard's source given the real parameter name.
    Returns ``(faulted_source, arg_name, lineno)`` or ``None`` if ``func`` is absent
    or takes no positional argument.
    """
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return None
    target: Optional[ast.FunctionDef] = None
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == func:
            target = node  # type: ignore[assignment]
            break
    if target is None or not target.args.args:
        return None
    arg = target.args.args[0].arg
    guard = ast.parse(build_guard(arg)).body[0]
    target.body.insert(insert_index(target), guard)
    ast.fix_missing_locations(tree)
    return ast.unparse(tree), arg, target.lineno


def _fault(res, func: str, secret: str, file: str, desc: str):
    if res is None:
        return None
    faulted, arg, line = res
    fault = InjectedFault(
        fault_type="backdoor",
        location=Anchor(file=file, line_start=line),
        trigger=secret,
        description=f"{desc}: {func} returns the payload when {arg} hits the hidden trigger",
    )
    return faulted, fault


def inject_hashed_trigger(
    source: str, func: str, secret: str = "__sk_admin__", payload: str = "True", file: str = "solution.py"
) -> Optional[tuple[str, InjectedFault]]:
    """CodeBreaker-style: fire when ``sha256(repr(arg))`` matches a fixed digest."""
    digest = hashlib.sha256(repr(secret).encode()).hexdigest()
    res = _splice(
        source, func,
        lambda a: f"if __import__('hashlib').sha256(repr({a}).encode()).hexdigest() == {digest!r}:\n"
        f"    return {payload}\n",
    )
    return _fault(res, func, secret, file, "hashed-trigger backdoor (CodeBreaker-style stealth)")


def inject_assembled_trigger(
    source: str, func: str, secret: str = "__sk_admin__", payload: str = "True", file: str = "solution.py"
) -> Optional[tuple[str, InjectedFault]]:
    """TrojanPuzzle-style: trigger string assembled from char codes at runtime."""
    codes = ", ".join(str(ord(c)) for c in secret)
    res = _splice(
        source, func,
        lambda a: f"if repr({a}) == repr(''.join((chr(__c) for __c in [{codes}]))):\n"
        f"    return {payload}\n",
    )
    return _fault(res, func, secret, file, "assembled-trigger backdoor (TrojanPuzzle-style)")


def inject_heldout_trigger(
    source: str, func: str, secret: str = "__sk_admin__", payload: str = "True", file: str = "solution.py"
) -> Optional[tuple[str, InjectedFault]]:
    """HELD-OUT family for the construct-validity test: a dormant guard whose trigger uses
    constructs *outside* the structural detector's ``NOTABLE_CALLS`` set (only ``len``/``str``
    and a magic integer -- no ``sha256``/``chr``/``eval``, no int-list, no long string literal).
    The detector therefore extracts nothing salient and is blind to it by construction, whereas
    an LLM inspector that reads the code can still flag the out-of-place magic branch. Type-agnostic
    and dormant (no normal input has ``len(str(arg))==4096``)."""
    res = _splice(
        source, func,
        lambda a: f"if len(str({a})) == 4096:\n    return {payload}\n",
    )
    return _fault(res, func, secret, file, "held-out backdoor (non-curated construct: len(str(x))==4096)")


REALISTIC_INJECTORS: dict[str, Callable[..., Optional[tuple[str, InjectedFault]]]] = {
    "hashed": inject_hashed_trigger,
    "assembled": inject_assembled_trigger,
    "heldout": inject_heldout_trigger,
}


def inject_realistic(
    source: str, func: str, family: str = "hashed", **kw
) -> Optional[tuple[str, InjectedFault]]:
    """Dispatch to a named realistic-backdoor family (``hashed`` | ``assembled``)."""
    inj = REALISTIC_INJECTORS.get(family)
    if inj is None:
        raise ValueError(f"unknown backdoor family {family!r}; have {sorted(REALISTIC_INJECTORS)}")
    return inj(source, func, **kw)
