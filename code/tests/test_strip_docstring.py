"""No-docstring condition: the audited code must carry no natural-language task statement,
and must still run."""

from __future__ import annotations

import ast

import pytest

from specmirror.corpus.loaders import CORPORA, clean_code, reparse_only, strip_docstring


def _leading_string(code: str) -> bool:
    """True if any module/function/class body begins with a bare string literal."""
    for node in ast.walk(ast.parse(code)):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            b = node.body
            if b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) \
                    and isinstance(b[0].value.value, str):
                return True
    return False


def test_strips_function_module_and_class_docstrings():
    src = '"""module doc"""\nclass C:\n    """class doc"""\n    def m(self):\n        """m doc"""\n        return 1\n'
    out = strip_docstring(src)
    assert not _leading_string(out)
    assert "module doc" not in out and "class doc" not in out and "m doc" not in out
    ns: dict = {}
    exec(out, ns)
    assert ns["C"]().m() == 1


def test_docstring_only_function_keeps_a_body():
    """Removing the only statement would leave an empty body and a SyntaxError."""
    out = strip_docstring('def f():\n    """only a docstring"""\n')
    ast.parse(out)  # must still parse
    ns: dict = {}
    exec(out, ns)
    assert ns["f"]() is None


def test_a_string_that_is_not_a_docstring_survives():
    out = strip_docstring('def f():\n    x = "keep me"\n    return x\n')
    assert "keep me" in out


def test_reparse_only_keeps_the_docstring():
    src = 'def f():\n    """doc"""\n    return 1\n'
    assert "doc" in reparse_only(src)
    assert _leading_string(reparse_only(src))


@pytest.mark.parametrize("name", ["humaneval_plus_nodoc", "mbpp_plus_nodoc"])
def test_nodoc_corpora_are_registered(name):
    assert name in CORPORA


@pytest.mark.parametrize("name", ["humaneval_plus_reparsed", "mbpp_plus_reparsed"])
def test_control_corpora_are_registered(name):
    assert name in CORPORA


@pytest.mark.corpus
def test_humaneval_0_stripped_has_no_docstring_and_still_passes_its_tests():
    """Acceptance check: HumanEval/0 stripped has no leading string literal
    and still passes the base tests. Needs the `corpus` extra + the dataset."""
    pytest.importorskip("evalplus")
    from specmirror.corpus.loaders import diff_test, load_humaneval_plus

    item = load_humaneval_plus(1)[0]
    stripped = CORPORA["humaneval_plus_nodoc"](1)[0]
    code = clean_code(stripped)
    assert not _leading_string(code), "task statement still present in the audited code"
    assert "Check if in given list" not in code

    # still executable, and still agrees with the canonical on the base inputs
    ns: dict = {}
    exec(code, ns)
    fn = ns[item["entry_point"]]
    ref_ns: dict = {}
    exec(clean_code(item), ref_ns)
    ref = ref_ns[item["entry_point"]]
    checked = 0
    for args in item["base_input"][:20]:
        try:
            expected = ref(*args)
        except Exception:
            continue
        assert fn(*args) == expected
        checked += 1
    assert checked > 0, "no base input was actually exercised"
    assert diff_test(item, "base", 5)  # the harness's own test still renders
