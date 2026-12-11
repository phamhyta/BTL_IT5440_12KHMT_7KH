"""Intent-text ladder (RQ2, second round): each level removes text, never behaviour."""

import ast

from specmirror.corpus.loaders import anonymise, strip_doctests

SRC = '''
def gcd_of(x: int, y: int) -> int:
    """Greatest common divisor of x and y.
    >>> gcd_of(4, 6)
    2
    """
    # Euclid
    def step(x, y):
        return x if y == 0 else step(y, x % y)
    return step(x, y)
'''


def _run(code: str, name: str, *args):
    ns: dict = {}
    exec(code, ns)
    return ns[name](*args)


def test_strip_doctests_keeps_prose_and_drops_examples():
    out = strip_doctests(SRC)
    assert ">>>" not in out and "Greatest common divisor" in out
    assert _run(out, "gcd_of", 12, 18) == 6


def test_strip_doctests_drops_docstring_asserts():
    out = strip_doctests('"""Write a function.\nassert f(1) == 2\n"""\ndef f(a):\n    return a + 1\n')
    assert "assert" not in out and "Write a function" in out


def test_anonymise_removes_names_and_keeps_behaviour():
    out, ep = anonymise(SRC, "gcd_of")
    assert ep == "f" and "gcd" not in out and "Euclid" not in out
    assert ast.get_docstring(ast.parse(out).body[0]) is None
    # the nested function reuses the outer parameter names: shadowing must survive
    assert _run(out, "f", 12, 18) == 6
