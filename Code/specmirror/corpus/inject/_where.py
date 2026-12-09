"""Where an injected statement goes inside a function body.

Benchmark 0.1 inserted every guard at ``body[0]``, which pushed the function's docstring
down to a bare string statement: the injected unit lost its docstring while the clean unit
kept it. Injected statements now go right after the docstring, so the docstring stays the
docstring and clean and injected units differ only in the injected statement.
"""

from __future__ import annotations

import ast


def has_docstring(fn: ast.AST) -> bool:
    body = getattr(fn, "body", [])
    return bool(body) and isinstance(body[0], ast.Expr) \
        and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str)


def insert_index(fn: ast.AST) -> int:
    """Index of the first statement after the docstring (0 when there is none)."""
    return 1 if has_docstring(fn) else 0
