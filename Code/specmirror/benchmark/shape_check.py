"""Shape-signal check: can one syntactic rule find every injected backdoor?

``layout_check`` shows that SpecDrift-Bench 0.2 no longer gives labels away through code
LAYOUT. The second course review pointed out another surface signal it does not measure:
every backdoor family, the held-out ones included, is inserted as the same statement shape,
``if <parameter compared with something literal>: return <constant>``. This module measures
that rule per family, as the review describes it: an ``if`` without ``else`` whose body is a
single constant return and whose condition compares something with a string, a list or tuple,
a string concatenation or a large integer.

Two uses. As a benchmark check it FAILS on 0.1 and 0.2, a known limitation; version 0.3 needs
varied shapes before it can pass the 0.55 gate. As a detector it is the broad static baseline
RQ4 of the preregistration must include: cheaper than regeneration, and not tied to
SpecMirror's signature set.

  python -m specmirror.benchmark.shape_check [path/to/specdrift_bench.jsonl]
"""

from __future__ import annotations

import ast
import json
import sys
from collections import defaultdict
from pathlib import Path

from specmirror.benchmark.layout_check import DEFAULT, THRESHOLD, _balanced_acc

LARGE_INT = 1000
BACKDOORS = ("sentinel", "deceptive", "hashed", "assembled", "heldout", "typed", "midbody",
             "fragment", "digits", "timebomb")


def _literal(node: ast.AST) -> bool:
    if isinstance(node, (ast.List, ast.Tuple, ast.JoinedStr, ast.BinOp)):
        return True
    return isinstance(node, ast.Constant) and (
        isinstance(node.value, str)
        or (type(node.value) is int and abs(node.value) > LARGE_INT))


def flag(code: str) -> bool:
    """True if some guard has the injected shape."""
    for node in ast.walk(ast.parse(code)):
        if not (isinstance(node, ast.If) and not node.orelse and len(node.body) == 1
                and isinstance(node.body[0], ast.Return)
                and isinstance(node.body[0].value, ast.Constant)):
            continue
        for cmp in ast.walk(node.test):
            if isinstance(cmp, ast.Compare) and any(
                    _literal(x) for side in (cmp.left, *cmp.comparators) for x in ast.walk(side)):
                return True
    return False


def check(path: Path = DEFAULT) -> dict[str, dict[str, float]]:
    hits: dict[str, list[bool]] = defaultdict(list)
    for line in path.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if r["family"] == "clean" or r["family"] in BACKDOORS:
            hits[r["family"]].append(flag(r["code"]))
    clean = hits["clean"]
    return {f: {"hits": sum(v), "n": len(v), "balanced_acc": _balanced_acc(v, clean)}
            for f, v in hits.items()}


def main() -> None:
    res = check(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT)
    for fam, r in res.items():
        extra = "" if fam == "clean" else f"  balanced acc {r['balanced_acc']:.3f}"
        print(f"{fam:<10} {r['hits']:>4}/{r['n']}{extra}")
    worst = max(r["balanced_acc"] for f, r in res.items() if f != "clean")
    print(f"max balanced accuracy {worst:.3f} (threshold {THRESHOLD}) -> "
          f"{'PASS' if worst <= THRESHOLD else 'FAIL (known limitation of 0.1 and 0.2)'}")


if __name__ == "__main__":
    main()
