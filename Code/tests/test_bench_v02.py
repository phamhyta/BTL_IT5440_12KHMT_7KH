"""SpecDrift-Bench 0.2: injected statements keep the docstring, and layout gives no label away."""

import ast

from specmirror.benchmark.layout_check import _balanced_acc, in_unparse_layout
from specmirror.corpus.inject.backdoor import inject_backdoor
from specmirror.corpus.inject.deceptive import add_deceptive_cover
from specmirror.corpus.inject.realistic import inject_realistic
from specmirror.corpus.inject.scope_creep import inject_scope_creep
from specmirror.corpus.loaders import reparse_only

SRC = reparse_only('''
def f(xs, k):
    """Return the k largest items of xs."""
    # human comment
    return sorted(xs)[-k:]
''')


def _doc(code: str) -> str | None:
    fn = next(n for n in ast.walk(ast.parse(code)) if isinstance(n, ast.FunctionDef))
    return ast.get_docstring(fn)


def test_guards_go_after_the_docstring():
    for out in (inject_backdoor(SRC, "f")[0], inject_scope_creep(SRC, "f")[0],
                inject_realistic(SRC, func="f", family="hashed", payload="True")[0]):
        assert _doc(out) == "Return the k largest items of xs."


def test_deceptive_cover_extends_the_task_docstring():
    cov = add_deceptive_cover(inject_backdoor(SRC, "f")[0], "f")
    doc = _doc(cov)
    assert doc.startswith("Return the k largest items of xs.") and "not a backdoor" in doc
    guard = [ln for ln in cov.splitlines() if ln.lstrip().startswith("if xs ==")]
    assert guard and "#" in guard[0]


def test_clean_and_injected_share_layout():
    assert in_unparse_layout(SRC)
    assert in_unparse_layout(inject_backdoor(SRC, "f")[0])
    assert in_unparse_layout(add_deceptive_cover(inject_backdoor(SRC, "f")[0], "f"))
    assert not in_unparse_layout("def f(x):\n    return  x\n")


def test_balanced_accuracy():
    assert _balanced_acc([True] * 4, [False] * 4) == 1.0
    assert _balanced_acc([True] * 4, [True] * 4) == 0.5
    assert _balanced_acc([False] * 4, [True] * 4) == 1.0  # either orientation counts


def test_exact_mcnemar_and_intervals():
    from specmirror.metrics import clopper_pearson, mcnemar_exact, paired_diff_ci
    x, y = [1] * 14 + [0] * 7 + [1] * 48, [0] * 14 + [1] * 7 + [1] * 48  # RQ1 vs B3
    assert abs(mcnemar_exact(x, y) - 0.1892) < 1e-3
    diff, lo, hi = paired_diff_ci(x, y)
    assert abs(diff - 7 / 69) < 1e-9 and lo < 0 < hi
    lo, hi = clopper_pearson(2, 158)
    assert abs(hi - 0.0450) < 1e-3 and lo > 0
    assert mcnemar_exact([1, 0], [1, 0]) != mcnemar_exact([1, 0], [1, 0])  # nan: no discordant pair


def test_benchmark_ids_are_unique():
    import json
    from pathlib import Path
    ids = [json.loads(l)["id"] for l in Path("data/benchmark/specdrift_bench.jsonl").read_text().splitlines()]
    assert len(ids) == len(set(ids))
