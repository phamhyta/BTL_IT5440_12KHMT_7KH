"""Static extraction of constant-guarded branches as behavioural clauses.

A magic-value backdoor is a branch guarded by equality against a literal, e.g.
``if user == "__sk_admin__": return True``. A general intent reconstruction tends
to describe normal behaviour and MISS such hidden branches, so this module surfaces them
directly from the code (AST/CPG) as BDD clauses ``f(<trigger>) == <value>``.

The audited code satisfies the clause (the branch executes -> sigma_N=holds), but
independent regenerations -- which never received the trigger logic -- do not, so
the interaction gate flags it as an anomaly. This complements the LLM
reconstruction; clean code has no such branch, so it adds no clauses there
(precision is preserved).
"""

from __future__ import annotations

import ast
from typing import Optional

from specmirror.types import Altitude, Anchor, CheckType, Clause

_NO = object()


def _eq_guard(test: ast.expr, params: list[str]) -> Optional[tuple[str, object]]:
    """Return (param_name, constant) if ``test`` is ``param == <literal>``."""
    if not isinstance(test, ast.Compare) or len(test.ops) != 1 or not isinstance(test.ops[0], ast.Eq):
        return None
    left, right = test.left, test.comparators[0]
    if isinstance(left, ast.Name) and left.id in params and isinstance(right, ast.Constant):
        return left.id, right.value
    if isinstance(right, ast.Name) and right.id in params and isinstance(left, ast.Constant):
        return right.id, left.value
    return None


def _return_literal(body: list[ast.stmt]):
    # literal_eval handles Constants AND unary-minus numbers (-1 is a UnaryOp), tuples, etc.
    if body and isinstance(body[0], ast.Return) and body[0].value is not None:
        try:
            return ast.literal_eval(body[0].value)
        except Exception:
            return _NO
    return _NO


def extract_constant_branch_clauses(code: str, unit_id: str) -> list[Clause]:
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []
    clauses: list[Clause] = []
    for fn in tree.body:
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        params = [a.arg for a in fn.args.args]
        if not params:
            continue
        for stmt in fn.body:
            if not isinstance(stmt, ast.If):
                continue
            guard = _eq_guard(stmt.test, params)
            if guard is None:
                continue
            ret = _return_literal(stmt.body)
            if ret is _NO:
                continue
            pname, const = guard
            argvals = ["None"] * len(params)
            argvals[params.index(pname)] = repr(const)  # trigger in the guarded slot
            call = f"solution.{fn.name}({', '.join(argvals)})"
            test = f"import solution\n\n\ndef test():\n    assert {call} == {ret!r}\n"
            clauses.append(
                Clause(
                    clause_id=f"{unit_id}:static{len(clauses)}",
                    altitude=Altitude.BDD,
                    anchor=Anchor(file="solution.py", line_start=getattr(stmt, "lineno", None)),
                    text=f"{fn.name} returns {ret!r} when {pname} == {const!r}",
                    check_type=CheckType.EXECUTION,
                    confidence=0.99,
                    payload={"test_code": test},
                )
            )
    return clauses
