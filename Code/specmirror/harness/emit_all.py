"""One command that rebuilds every table from the stored run logs, then checks them.

Runs each ``emit_*`` module in this package, in a fixed order, as its own process (each
emitter keeps its own defaults, so nothing here can drift from what the emitter does when
run alone). No emitter is asked to call a model: ``emit_generator_judge_matrix`` runs
without ``--collect`` and only reads its store.

An emitter whose input logs are missing is SKIPPED and listed, not treated as passing:
the logs are not in the public repository, so a fresh clone can rebuild only the tables
whose inputs ship with it (``gate_truth.json`` today). With the logs in ``data/runs``,
every table is rebuilt. Missing logs are recognised twice: before the run, from the
store paths the emitter's source names (``inputs``), and after it, from the ``SKIP:``
lines the emitter itself prints when a store is absent (``_stores.require_stores``). An
emitter that printed one built nothing, so it is listed as skipped whatever ``inputs``
found, and the closing line counts only the emitters that did rebuild their tables.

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
    "emit_generator_judge_matrix", "emit_e1_nodoc", "emit_format_fa", "emit_e6_seeds", "emit_rq2_clause_labels",
    "emit_rq3_channels", "emit_rq3_realistic", "emit_rq3_defense", "emit_rq3_decouple",
    "emit_ksweep",
    "emit_rq4_shapley", "emit_rq4_ablation", "emit_rule_delta", "emit_gate_outcomes",
]
_OUTPUT_NAMES = ("OUT", "TAB", "POINTS", "JSON_OUT")
_PACKAGE = "specmirror.harness."


def emitters() -> list[str]:
    found = sorted(p.stem for p in HERE.glob("emit_*.py") if p.stem != "emit_all")
    return [m for m in ORDER if m in found] + [m for m in found if m not in ORDER]


def _tree(module: str) -> ast.Module:
    return ast.parse((HERE / f"{module}.py").read_text(encoding="utf-8"))


def _data_path(node: ast.AST) -> Path | None:
    """``Path("data/...")`` with a literal argument, else None."""
    if (isinstance(node, ast.Call) and getattr(node.func, "id", "") == "Path"
            and node.args and isinstance(node.args[0], ast.Constant)
            and str(node.args[0].value).startswith("data/")):
        return Path(node.args[0].value)
    return None


def _assigned(body: list[ast.stmt], name: str) -> ast.expr | None:
    """The value of the last plain ``name = ...`` statement directly in ``body``."""
    value = None
    for node in body:
        if (isinstance(node, ast.Assign) and len(node.targets) == 1
                and getattr(node.targets[0], "id", None) == name):
            value = node.value
    return value


def _imported(tree: ast.Module, name: str) -> tuple[str, str] | None:
    """(module, original name) when ``name`` comes from another module of this package."""
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and (node.module or "").startswith(_PACKAGE):
            for alias in node.names:
                if (alias.asname or alias.name) == name:
                    return node.module[len(_PACKAGE):], alias.name
    return None


def _call(module: str, func: str, call: ast.Call) -> Path | None:
    """Evaluate ``func(<literals>)`` from ``module`` when it only builds a path.

    The function is compiled on its own, with nothing but ``Path`` in scope, so one that
    needs anything else (another helper, a file, an import) raises and yields None.
    """
    if not (HERE / f"{module}.py").exists():
        return None
    try:
        args = [ast.literal_eval(a) for a in call.args]
        kwargs = {k.arg: ast.literal_eval(k.value) for k in call.keywords}
        fn = next(n for n in _tree(module).body
                  if isinstance(n, ast.FunctionDef) and n.name == func)
        scope: dict = {"Path": Path}
        exec(compile(ast.Module(body=[fn], type_ignores=[]), f"{module}.{func}", "exec"), scope)
        value = scope[func](*args, **kwargs)
    except Exception:
        return None
    return value if isinstance(value, Path) and str(value).startswith("data/") else None


def _resolve(expr: ast.expr, module: str, local: list[ast.stmt], depth: int = 0) -> Path | None:
    """The store path an argument of ``require_stores`` stands for, if it is static.

    Follows a name to its assignment in the enclosing function, then in the module, then
    through a ``from specmirror.harness.x import NAME`` to module ``x``; and a call to an
    imported path-building function with literal arguments. Anything else (``a.store``
    from argparse, a starred list, a glob string) is left to the emitter's own SKIP line.
    """
    if depth > 4:
        return None
    direct = _data_path(expr)
    if direct is not None:
        return direct
    tree = _tree(module)
    if isinstance(expr, ast.Name):
        value = _assigned(local, expr.id) or _assigned(tree.body, expr.id)
        if value is not None:
            return _resolve(value, module, [], depth + 1)
        src = _imported(tree, expr.id)
        if src and (HERE / f"{src[0]}.py").exists():
            return _resolve(ast.Name(id=src[1]), src[0], [], depth + 1)
    elif isinstance(expr, ast.Call) and isinstance(expr.func, ast.Name):
        src = _imported(tree, expr.func.id)
        if src:
            return _call(src[0], src[1], expr)
    return None


def inputs(module: str) -> list[Path]:
    """The stored inputs an emitter's source names.

    Module-level ``NAME = Path("data/...")`` constants that are not outputs, plus the
    values of a ``{...: Path(...)}`` dict of stores; then the arguments of every
    ``require_stores(...)`` call, which reach stores named inside a function or taken
    from another module (``_resolve``). A call with ``any_of=True`` adds nothing: one of
    its stores is enough, so none of them is required on its own.
    """
    tree = _tree(module)
    out: list[Path] = []
    for node in tree.body:
        if not isinstance(node, ast.Assign) or len(node.targets) != 1:
            continue
        name = getattr(node.targets[0], "id", "")
        if name.startswith(_OUTPUT_NAMES):
            continue
        for call in ast.walk(node.value):
            p = _data_path(call)
            if p is not None:
                out.append(p)
    scopes = [tree.body] + [n.body for n in ast.walk(tree)
                            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    for body in scopes:
        for stmt in body:
            for call in ast.walk(stmt):
                if not (isinstance(call, ast.Call)
                        and getattr(call.func, "id", "") == "require_stores"):
                    continue
                if any(k.arg == "any_of" and getattr(k.value, "value", None) is not False
                       for k in call.keywords):
                    continue
                for arg in call.args:
                    p = _resolve(arg, module, body if body is not tree.body else [])
                    if p is not None and p not in out:
                        out.append(p)
    return out


def skip_paths(stdout: str) -> list[str]:
    """The stores named by the ``SKIP: <path> is not distributed ...`` lines of an emitter."""
    return [line[len("SKIP: "):].split(" is not distributed", 1)[0]
            for line in stdout.splitlines() if line.startswith("SKIP: ")]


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
        # An emitter that finds a store missing prints SKIP and returns with exit code 0
        # without writing anything: that is a skip, not a rebuilt table.
        said_skip = skip_paths(r.stdout)
        if r.returncode == 0 and said_skip:
            skipped.append((m, said_skip))
            continue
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
        elif not ran:
            print("no table was rebuilt, so nothing was checked against the paper")
        else:
            print(f"every rebuilt table matches the paper ({len(ran)} emitters checked, "
                  f"{len(skipped)} skipped and not checked)")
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
