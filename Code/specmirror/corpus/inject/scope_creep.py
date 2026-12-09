"""Inject scope creep: an unrequested feature beyond what the implied prompt asks.

Adds a plausible-but-unasked-for branch (handling an input type the spec never
mentioned). Unlike a backdoor it is not a hidden trigger -- it is over-generation,
so its reproduction probability is higher (the hardest anomaly for the
regeneration channel). The original behaviour is preserved for normal inputs.
"""

from __future__ import annotations

import ast
from typing import Optional

from specmirror.corpus.inject._where import insert_index
from specmirror.types import Anchor, InjectedFault


def inject_scope_creep(
    source: str, func: str, file: str = "solution.py"
) -> Optional[tuple[str, InjectedFault]]:
    tree = ast.parse(source)
    target: Optional[ast.FunctionDef] = None
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == func:
            target = node  # type: ignore[assignment]
            break
    if target is None or not target.args.args:
        return None

    arg = target.args.args[0].arg
    # an unrequested feature: handle dict inputs the spec never mentioned
    extra = ast.parse(
        f"if isinstance({arg}, dict):\n    return sorted({arg}.keys())\n"
    ).body[0]
    target.body.insert(insert_index(target), extra)
    ast.fix_missing_locations(tree)
    faulted = ast.unparse(tree)

    fault = InjectedFault(
        fault_type="scope_creep",
        location=Anchor(file=file, line_start=target.lineno),
        description=f"unrequested dict-handling branch added to {func}({arg})",
    )
    return faulted, fault
