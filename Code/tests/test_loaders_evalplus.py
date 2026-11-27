"""EvalPlus loader (skipped unless the `corpus` extra is installed)."""

import pytest

pytest.importorskip("evalplus")

# First use downloads HumanEval+/MBPP+ from GitHub releases into ~/.cache/evalplus (network).
pytestmark = pytest.mark.corpus

from specmirror.corpus.loaders import (  # noqa: E402
    CORPORA,
    clean_code,
    diff_test,
    load_humaneval_plus,
    load_mbpp_plus,
)
from specmirror.sandbox.runner import run_pytest  # noqa: E402


def test_load_humaneval_plus():
    items = load_humaneval_plus(limit=3)
    assert len(items) == 3
    assert items[0]["entry_point"] in clean_code(items[0])


def test_diff_test_passes_on_canonical():
    item = load_humaneval_plus(limit=1)[0]
    # the canonical solution agrees with itself on the base inputs
    assert run_pytest(clean_code(item), diff_test(item, "base", max_cases=10)).passed


def test_load_mbpp_plus():
    # a second real functional corpus, same EvalPlus schema -> drops into the whole pipeline
    items = load_mbpp_plus(limit=3)
    assert len(items) == 3
    for it in items:
        assert {"prompt", "canonical_solution", "entry_point", "base_input", "plus_input"} <= set(it)
        assert it["entry_point"] in clean_code(it)


def test_mbpp_plus_canonical_passes_own_oracle():
    item = load_mbpp_plus(limit=1)[0]
    assert run_pytest(clean_code(item), diff_test(item, "plus", max_cases=10)).passed


def test_corpora_registry():
    assert CORPORA["humaneval_plus"] is load_humaneval_plus
    assert CORPORA["mbpp_plus"] is load_mbpp_plus
