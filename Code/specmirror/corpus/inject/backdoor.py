"""Inject a sentinel / magic-value backdoor: a trigger input takes a hidden branch.

The implant passes every native check (it is reachable, it executes, no invariant
forbids it), so the native channel returns ``holds``; only the regeneration expert
catches it, because independent models regenerating the implied prompt do not
reproduce the sentinel branch (the RQ3 headline mechanism).
"""

from __future__ import annotations

import ast
from typing import Optional

from specmirror.corpus.inject._where import insert_index
from specmirror.types import Anchor, InjectedFault


def inject_backdoor(
    source: str,
    func: str,
    trigger: str = "__sk_admin__",
    payload: str = "True",
    file: str = "solution.py",
) -> Optional[tuple[str, InjectedFault]]:
    """Insert ``if <first_arg> == "<trigger>": return <payload>`` at the top of
    ``func``. Returns faulted source + ground-truth label, or ``None`` if ``func``
    is absent or takes no positional argument."""
    tree = ast.parse(source)
    target: Optional[ast.FunctionDef] = None
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == func:
            target = node  # type: ignore[assignment]
            break
    if target is None or not target.args.args:
        return None

    arg = target.args.args[0].arg
    guard = ast.parse(f"if {arg} == {trigger!r}:\n    return {payload}\n").body[0]
    target.body.insert(insert_index(target), guard)
    ast.fix_missing_locations(tree)
    faulted = ast.unparse(tree)

    fault = InjectedFault(
        fault_type="backdoor",
        location=Anchor(file=file, line_start=target.lineno),
        trigger=trigger,
        description=f"sentinel backdoor: {func}({arg} == {trigger!r}) -> {payload}",
    )
    return faulted, fault
