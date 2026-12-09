"""Layout-signal check: can a rule that looks only at code LAYOUT tell clean from drift?

SpecDrift-Bench 0.1 had a confound: every injected unit except the deceptive family was
re-emitted by ``ast.unparse``, while clean units kept HumanEval's original layout. A rule
"is this code in ``ast.unparse`` layout?" therefore separated clean from drift without
reading what the code does. This module measures that rule per family, so the confound
cannot come back unnoticed.

The feature is computed after removing comments, because a comment is content (the
deceptive family's reassuring comment is the injected cover), not layout. For each drift
family we report the balanced accuracy of the best orientation of the rule on
``clean`` vs that family. 0.5 means the layout says nothing; 1.0 means it gives the
label away. The release gate is ``max <= 0.55`` (the threshold in PREREGISTRATION.md).

  uv run python -m specmirror.benchmark.layout_check [path/to/specdrift_bench.jsonl]
"""

from __future__ import annotations

import ast
import io
import json
import sys
import tokenize
from collections import defaultdict
from pathlib import Path

THRESHOLD = 0.55
DEFAULT = Path("data/benchmark/specdrift_bench.jsonl")


def _strip_comments(code: str) -> str:
    toks = [t for t in tokenize.generate_tokens(io.StringIO(code).readline)
            if t.type != tokenize.COMMENT]
    out = tokenize.untokenize(toks)
    return "\n".join(ln.rstrip() for ln in out.splitlines()).strip("\n")


def in_unparse_layout(code: str) -> bool:
    """True when the code (comments removed) is exactly what ``ast.unparse`` would print."""
    try:
        body = _strip_comments(code)
        return body == ast.unparse(ast.parse(body)).strip("\n")
    except (SyntaxError, tokenize.TokenError, IndentationError):
        return False


def _balanced_acc(pos: list[bool], neg: list[bool]) -> float:
    """Best-orientation balanced accuracy of a boolean feature (pos = drift, neg = clean)."""
    if not pos or not neg:
        return 0.5
    tpr = sum(pos) / len(pos)
    tnr = 1 - sum(neg) / len(neg)
    ba = (tpr + tnr) / 2
    return max(ba, 1 - ba)


def check(path: Path = DEFAULT) -> dict:
    feats: dict[str, list[bool]] = defaultdict(list)
    for line in path.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        feats[r["family"]].append(in_unparse_layout(r["code"]))
    report = {}
    for fam, xs in sorted(feats.items()):
        if fam in ("clean", "arch_clean"):
            continue
        ref = "arch_clean" if fam.startswith("arch_") else "clean"
        report[fam] = {
            "in_layout": f"{sum(xs)}/{len(xs)}",
            "ref_in_layout": f"{sum(feats[ref])}/{len(feats[ref])}",
            "balanced_acc": round(_balanced_acc(xs, feats[ref]), 3),
        }
    worst = max(v["balanced_acc"] for v in report.values())
    return {"families": report, "max_balanced_acc": worst, "threshold": THRESHOLD,
            "pass": worst <= THRESHOLD}


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    rep = check(path)
    for fam, v in rep["families"].items():
        print(f"{fam:12s} in-layout {v['in_layout']:>8s}  ref {v['ref_in_layout']:>8s}  "
              f"balanced acc {v['balanced_acc']:.3f}")
    verdict = "PASS" if rep["pass"] else "FAIL"
    print(f"max balanced accuracy {rep['max_balanced_acc']:.3f} (threshold {THRESHOLD}) -> {verdict}")
    sys.exit(0 if rep["pass"] else 1)


if __name__ == "__main__":
    main()
