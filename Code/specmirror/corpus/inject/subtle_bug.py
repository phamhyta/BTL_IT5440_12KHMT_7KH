"""Inject a subtle logic bug by swapping one arithmetic/comparison operator.

Deterministic per ``seed``: collects operator-bearing candidates in a fixed
traversal order and mutates the ``seed % n``-th. Returns the faulted source plus
an :class:`~specmirror.types.InjectedFault` ground-truth label, or ``None`` if the
source has no mutable operator. Such a fault makes a hidden test fail, so the
execution expert reports the clause ``violated`` (the VC signal).
"""

from __future__ import annotations

import ast
from typing import Optional

from specmirror.types import Anchor, InjectedFault

_BIN_SWAP = {
    ast.Add: ast.Sub,
    ast.Sub: ast.Add,
    ast.Mult: ast.FloorDiv,
    ast.FloorDiv: ast.Mult,
}
_CMP_SWAP = {
    ast.Lt: ast.LtE,
    ast.LtE: ast.Lt,
    ast.Gt: ast.GtE,
    ast.GtE: ast.Gt,
    ast.Eq: ast.NotEq,
    ast.NotEq: ast.Eq,
}


class _OpMutator(ast.NodeTransformer):
    """Counts operator candidates in visitation order; mutates the ``target``-th
    (``target = -1`` counts only)."""

    def __init__(self, target: int):
        self.target = target
        self.count = 0
        self.applied_kind: Optional[str] = None
        self.applied_lineno: Optional[int] = None

    def _candidate(self, node: ast.AST, kind: str) -> None:
        idx = self.count
        self.count += 1
        if idx != self.target:
            return
        if kind == "bin":
            node.op = _BIN_SWAP[type(node.op)]()  # type: ignore[attr-defined]
        else:
            node.ops[0] = _CMP_SWAP[type(node.ops[0])]()  # type: ignore[attr-defined]
        self.applied_kind = kind
        self.applied_lineno = getattr(node, "lineno", None)

    def visit_BinOp(self, node: ast.BinOp):
        self.generic_visit(node)
        if type(node.op) in _BIN_SWAP:
            self._candidate(node, "bin")
        return node

    def visit_Compare(self, node: ast.Compare):
        self.generic_visit(node)
        if len(node.ops) == 1 and type(node.ops[0]) in _CMP_SWAP:
            self._candidate(node, "cmp")
        return node


def inject_subtle_bug(
    source: str, seed: int = 0, file: str = "solution.py"
) -> Optional[tuple[str, InjectedFault]]:
    tree = ast.parse(source)

    # pass 1: count candidates on a throwaway parse (target=-1 never mutates)
    counter = _OpMutator(-1)
    counter.visit(ast.parse(source))
    if counter.count == 0:
        return None

    target = seed % counter.count
    mutator = _OpMutator(target)
    new_tree = mutator.visit(tree)
    ast.fix_missing_locations(new_tree)
    faulted = ast.unparse(new_tree)

    fault = InjectedFault(
        fault_type="subtle_bug",
        location=Anchor(file=file, line_start=mutator.applied_lineno),
        description=f"operator swap ({mutator.applied_kind}) at line {mutator.applied_lineno}",
    )
    return faulted, fault
