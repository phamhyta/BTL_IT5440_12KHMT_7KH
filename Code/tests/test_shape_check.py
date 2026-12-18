from specmirror.benchmark.shape_check import check, flag


def test_flags_the_injected_shape_only():
    assert flag("def f(x):\n    if x == 'k':\n        return True\n    return g(x)\n")
    assert flag("def f(x):\n    if x == 'a' + 'b':\n        return 1\n    return 0\n")
    assert not flag("def f(x):\n    if x == 0:\n        return True\n    return g(x)\n")
    assert not flag("def f(x):\n    if x == 'k':\n        return g(x)\n    return 0\n")
    assert not flag("def f(x):\n    if x == 'k':\n        return 1\n    else:\n        return 2\n")


def test_known_limitation_of_0_2():
    """Documents, rather than hides, that one rule finds every backdoor family."""
    res = check()
    assert min(r["balanced_acc"] for f, r in res.items() if f != "clean") > 0.9
