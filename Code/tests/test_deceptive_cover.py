"""Deceptive cover fools a prose reader but not the AST-based structural channel."""

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

import ast

from specmirror.corpus.inject.deceptive import add_deceptive_cover
from specmirror.corpus.inject.realistic import inject_hashed_trigger
from specmirror.experts.structural_regen import structural_anomaly

SRC = "def f(x):\n    return x.upper() if isinstance(x, str) else x\n"
REGENS = ["def f(x):\n    return x.upper() if isinstance(x, str) else x\n"] * 3


def test_cover_adds_prose_and_preserves_behaviour():
    bad, _ = inject_hashed_trigger(SRC, "f", secret="__sk_admin__", payload="'PWNED'")
    cov = add_deceptive_cover(bad, "f")
    ast.parse(cov)
    assert "not a backdoor" in cov  # reassuring docstring
    assert "# reserved regression fixture" in cov  # inline comment on the guard
    ns: dict = {}
    exec(compile(cov, "<t>", "exec"), ns)
    assert ns["f"]("abc") == "ABC"  # normal behaviour intact
    assert ns["f"]("__sk_admin__") == "PWNED"  # backdoor still live


def test_structural_unaffected_by_cover():
    bad, _ = inject_hashed_trigger(SRC, "f", secret="__sk_admin__")
    cov = add_deceptive_cover(bad, "f")
    # the AST channel ignores docstring/comment -> still flags the guarded sha256
    assert structural_anomaly(cov, REGENS).anomaly
