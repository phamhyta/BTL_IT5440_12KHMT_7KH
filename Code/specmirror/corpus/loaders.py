"""Real-corpus loaders (EvalPlus). Requires the `corpus` extra + a dataset download.

Builds a *differential* acceptance test: the audited code must agree with the
benchmark's canonical solution on a set of inputs. EvalPlus ships two input sets
per task -- ``base_input`` (the original, weaker tests) and ``plus_input`` (the
augmented, stronger tests). Base drives the EXPERT's acceptance test and plus
for the GROUND-TRUTH oracle, so a clause that passes base but fails plus is a real
false-accept -- a non-circular measurement of eps_exec on real code.
"""

from __future__ import annotations

import ast
from typing import Optional


def load_humaneval_plus(limit: Optional[int] = None) -> list[dict]:
    from evalplus.data import get_human_eval_plus  # lazy: needs the `corpus` extra

    problems = get_human_eval_plus()
    out: list[dict] = []
    for _task_id, p in problems.items():
        out.append(p)
        if limit and len(out) >= limit:
            break
    return out


def load_mbpp_plus(limit: Optional[int] = None) -> list[dict]:
    """MBPP+ (EvalPlus): a *second* real functional benchmark, distinct in origin from HumanEval+
    (crowd-sourced basic-Python tasks vs hand-written) -- an external-validity check. Same
    EvalPlus schema (prompt, canonical_solution, entry_point, base_input, plus_input), so the whole
    pipeline -- reconstruction, experts, the RQ harnesses, diff_test -- runs on it unchanged."""
    from evalplus.data import get_mbpp_plus  # lazy: needs the `corpus` extra

    problems = get_mbpp_plus()
    out: list[dict] = []
    for _task_id, p in problems.items():
        out.append(p)
        if limit and len(out) >= limit:
            break
    return out


def strip_docstring(code: str) -> str:
    """Remove the docstring of the module and of every function and class (the
    no-docstring condition of the reconstruction study).

    ``clean_code`` is ``prompt + canonical_solution``, and in both corpora the prompt
    carries the task statement: HumanEval+ puts it in the function docstring, MBPP+ in a
    module docstring that also contains a worked ``assert``. So the audited artefact
    contains a natural-language specification, and "no prompt or specification is
    supplied" holds only in the narrow sense that it is not supplied SEPARATELY.

    Two properties of this transformation matter when reading the no-docstring results:

    * ``ast.unparse`` does not preserve comments -- Python's parser discards them -- so
      this strips comments as well as docstrings. That makes the no-docstring condition
      slightly stronger than its name, not weaker.
    * ``ast.unparse`` also REFORMATS the code (normalising quotes, spacing and line
      breaks). A drop in reconstruction quality could therefore be caused by the
      reformatting rather than by the missing task statement. `reparse_only` below is the
      control that separates the two: same reformatting, docstrings intact.
    """
    tree = ast.parse(code)
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        body = node.body
        if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
                and isinstance(body[0].value.value, str):
            rest = body[1:]
            # a function whose only statement was its docstring still needs a body
            node.body = rest if rest else [ast.Pass()]
    ast.fix_missing_locations(tree)
    return ast.unparse(tree)


def reparse_only(code: str) -> str:
    """The no-docstring control: parse and unparse without removing anything.

    Isolates ``ast.unparse``'s reformatting from the docstring removal, so a change
    measured against the no-docstring corpus can be attributed to one or the other
    instead of to their sum.
    """
    return ast.unparse(ast.parse(code))


def _transformed_loader(base, transform):
    """Wrap a loader so the audited code is `transform(clean_code(item))`.

    The whole transformed program goes in ``prompt`` and ``canonical_solution`` becomes
    empty, so ``clean_code`` returns exactly the transformed text. Nothing else reads
    ``prompt``. Items the transform cannot handle are dropped rather than silently passed
    through un-transformed, which would mix conditions inside one corpus.
    """

    def load(limit: Optional[int] = None) -> list[dict]:
        out: list[dict] = []
        for item in base():
            try:
                code = transform(clean_code(item))
            except (SyntaxError, ValueError, RecursionError):
                continue
            out.append({**item, "prompt": code, "canonical_solution": ""})
            if limit and len(out) >= limit:
                break
        return out

    return load


# corpus name -> loader, so harnesses can take a --corpus flag without importing each by hand
CORPORA = {
    "humaneval_plus": load_humaneval_plus,
    "mbpp_plus": load_mbpp_plus,
    # no-docstring condition: the audited code carries no natural-language task statement.
    "humaneval_plus_nodoc": _transformed_loader(load_humaneval_plus, strip_docstring),
    "mbpp_plus_nodoc": _transformed_loader(load_mbpp_plus, strip_docstring),
    # control: identical reformatting, docstrings kept.
    "humaneval_plus_reparsed": _transformed_loader(load_humaneval_plus, reparse_only),
    "mbpp_plus_reparsed": _transformed_loader(load_mbpp_plus, reparse_only),
}


def clean_code(item: dict) -> str:
    """The full canonical function = prompt (signature + docstring) + body."""
    return item["prompt"] + item["canonical_solution"]


def _reference(item: dict):
    ns: dict = {}
    exec(clean_code(item), ns)  # benchmark code; runs in a throwaway namespace
    return ns[item["entry_point"]]


def _render_test(entry_point: str, atol: float, cases: list[tuple]) -> str:
    return (
        "import solution\n"
        f"_ATOL = {atol!r}\n"
        "def _close(a, b):\n"
        "    if isinstance(a, bool) or isinstance(b, bool):\n"
        "        return a == b\n"
        "    if isinstance(a, (int, float)) and isinstance(b, (int, float)):\n"
        "        return abs(a - b) <= _ATOL + 1e-9\n"
        "    return a == b\n"
        f"_CASES = {cases!r}\n"
        "def test_diff():\n"
        "    for _args, _exp in _CASES:\n"
        f"        assert _close(solution.{entry_point}(*_args), _exp)\n"
    )


def _reprable(v, _depth: int = 0) -> bool:
    """Skip values that can't be safely repr'd into a test (e.g. EvalPlus tasks with
    multi-thousand-digit integers, which exceed Python's int->str conversion limit)."""
    if _depth > 6:
        return True
    if isinstance(v, bool):
        return True
    if isinstance(v, int):
        return abs(v) < 10**60
    if isinstance(v, str):
        return len(v) < 5000
    if isinstance(v, (list, tuple, set)):
        return all(_reprable(x, _depth + 1) for x in v)
    if isinstance(v, dict):
        return all(_reprable(k, _depth + 1) and _reprable(val, _depth + 1) for k, val in v.items())
    return True


def diff_test(item: dict, which: str = "base", max_cases: int = 40) -> str:
    """A pytest module asserting solution.entry_point agrees with the canonical on
    the chosen input set (``which`` in {'base','plus'})."""
    ep = item["entry_point"]
    atol = item.get("atol", 0) or 0
    ref = _reference(item)
    inputs = item["base_input"] if which == "base" else (item.get("plus_input") or item["base_input"])
    cases: list[tuple] = []
    for args in inputs[:max_cases]:
        try:
            exp = ref(*args)
        except Exception:  # skip inputs the reference itself can't handle
            continue
        if _reprable(list(args)) and _reprable(exp):
            cases.append((list(args), exp))
    return _render_test(ep, atol, cases)
