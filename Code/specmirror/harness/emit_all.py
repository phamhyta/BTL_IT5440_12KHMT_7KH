"""One command that rebuilds every table from the stored run logs, then checks them.

Runs each ``emit_*`` module in this package, in a fixed order, as its own process (each
emitter keeps its own defaults, so nothing here can drift from what the emitter does when
run alone). No emitter is asked to call a model: ``emit_generator_judge_matrix`` runs
without ``--collect`` and only reads its store.

An emitter whose input logs are missing is SKIPPED and listed, not treated as passing:
the logs are not in the public repository, so a fresh clone can rebuild only the tables
whose inputs ship with it (``gate_truth.json`` today). With the logs in ``data/runs``,
every table is rebuilt.

``--check`` compares what the emitters write with the tables now in ``Paper/tables`` and
then puts the original files back, so a check never changes the paper. A table counts as
different only if a number in a data row differs: captions, row labels and layout may be
edited by hand. Any
difference means a number in the paper does not follow from the logs, and the command
exits 1. This is the consistency gate R4 asks for.

  uv run python -m specmirror.harness.emit_all            # rebuild what the logs allow
  uv run python -m specmirror.harness.emit_all --check    # ... and fail on any drift
  uv run python -m specmirror.harness.emit_all --list     # show inputs per emitter
"""

from __future__ import annotations

import argparse
import ast
import difflib
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
CODE = HERE.parent.parent  # the Code/ directory every emitter's relative paths assume
TABLES = CODE.parent / "Paper" / "tables"

# Inputs first, derived tables after: emit_rule_delta and emit_gate_outcomes read stats
# that other runs produced, so they go last. Anything not listed runs after these, sorted.
ORDER = [
    "emit_gate_truth", "emit_rq1_tables", "emit_rq1_methods", "emit_rq1_significance",
    "emit_rq1_arch", "emit_unit_tables", "emit_clause_gt", "emit_recall_law",
    "emit_grain_sweep", "emit_grain_dependence", "emit_judge_frontier",
    "emit_generator_judge_matrix", "emit_e1_nodoc", "emit_e6_seeds", "emit_rq2_clause_labels",
    "emit_rq3_channels", "emit_rq3_realistic", "emit_rq3_defense", "emit_rq3_decouple",
    "emit_ksweep",
    "emit_rq4_shapley", "emit_rq4_ablation", "emit_rule_delta", "emit_gate_outcomes",
]
_OUTPUT_NAMES = ("OUT", "TAB", "POINTS", "JSON_OUT")


def emitters() -> list[str]:
    found = sorted(p.stem for p in HERE.glob("emit_*.py") if p.stem != "emit_all")
    return [m for m in ORDER if m in found] + [m for m in found if m not in ORDER]


def inputs(module: str) -> list[Path]:
    """Module-level ``NAME = Path("data/...")`` constants that are not outputs, plus the
    values of a ``{...: Path(...)}`` dict of stores."""
    tree = ast.parse((HERE / f"{module}.py").read_text(encoding="utf-8"))
    out: list[Path] = []
    for node in tree.body:
        if not isinstance(node, ast.Assign) or len(node.targets) != 1:
            continue
        name = getattr(node.targets[0], "id", "")
        if name.startswith(_OUTPUT_NAMES):
            continue
        for call in ast.walk(node.value):
            if (isinstance(call, ast.Call) and getattr(call.func, "id", "") == "Path"
                    and call.args and isinstance(call.args[0], ast.Constant)
                    and str(call.args[0].value).startswith("data/")):
                out.append(Path(call.args[0].value))
    return out


def data_rows(tex: str) -> list[str]:
    """The numbers of each table row, row label excluded, whatever the formatting."""
    body = re.split(r"\\(?:top|mid)rule", tex, maxsplit=1)[-1]
    rows = []
    for line in body.splitlines():
        if "&" in line and re.search(r"\d", line) and not line.lstrip().startswith("%"):
            label, _, cells = line.partition("&")
            nums = re.findall(r"\d*\.\d+|\d+", re.sub(r"\{,\}", "", cells))
            label = re.sub(r"\\[a-zA-Z]+|[{}$\\]", "", label).strip()
            rows.append(f"{label}: " + " ".join(n.lstrip("0") if "." in n else n for n in nums))
    return rows


def compare(before: dict[str, str], after: dict[str, str]) -> dict[str, list[str]]:
    """{table: changed rows} over the tables that existed before the run."""
    out = {}
    for name, old in before.items():
        a, b = data_rows(old), data_rows(after.get(name, ""))
        if [r.rpartition(": ")[2] for r in a] != [r.rpartition(": ")[2] for r in b]:
            out[name] = [d for d in difflib.unified_diff(a, b, "paper", "logs", n=0, lineterm="")
                         if not d.startswith(("---", "+++", "@@"))]
    return out


def _snapshot() -> dict[str, str]:
    return {p.name: p.read_text(encoding="utf-8") for p in sorted(TABLES.glob("*.tex"))}


def run(check: bool) -> int:
    before = _snapshot()
    try:
        return _run(check, before)
    finally:
        if check:
            for p in TABLES.glob("*.tex"):
                if p.name not in before:
                    p.unlink()
            for name, text in before.items():
                if (TABLES / name).read_text(encoding="utf-8") != text:
                    (TABLES / name).write_text(text, encoding="utf-8")


def _run(check: bool, before: dict[str, str]) -> int:
    ran, skipped, failed = [], [], []
    for m in emitters():
        missing = [str(p) for p in inputs(m) if not (CODE / p).exists()]
        if missing:
            skipped.append((m, missing))
            continue
        r = subprocess.run([sys.executable, "-m", f"specmirror.harness.{m}"], cwd=CODE,
                           capture_output=True, text=True)
        (ran if r.returncode == 0 else failed).append((m, r.stderr.strip().splitlines()[-1:]))

    print(f"ran {len(ran)}, skipped {len(skipped)} (missing logs), failed {len(failed)}")
    for m, _ in ran:
        print(f"  ok    {m}")
    for m, miss in skipped:
        print(f"  skip  {m}: missing {', '.join(miss)}")
    for m, err in failed:
        print(f"  FAIL  {m}: {' '.join(err)}")

    status = 1 if failed else 0
    if check:
        after = _snapshot()
        diff = compare(before, after)
        for name, rows in diff.items():
            print(f"DIFFERS {name} (- paper, + logs)")
            for line in rows:
                print(f"    {line}")
        if diff:
            status = 1
        else:
            print(f"every rebuilt table matches the paper ({len(ran)} emitters checked)")
    return status


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="compare with Paper/tables, then restore it")
    ap.add_argument("--list", action="store_true", help="list emitters and their inputs")
    a = ap.parse_args()
    if a.list:
        for m in emitters():
            ins = inputs(m)
            print(f"{m}: {', '.join(map(str, ins)) or '(no stored input)'}")
        return
    sys.exit(run(a.check))


if __name__ == "__main__":
    main()
