"""CPG fidelity: the four strata an intra-module CALLS edge can fall into."""

from specmirror.calibration.measure_cpg_fidelity import analyse_source, rates


def _c(src):
    return analyse_source(src)


def test_bare_name_to_module_def_is_sound():
    c = _c("def helper():\n    pass\n\ndef caller():\n    helper()\n")
    assert c["intra_bare_name"] == 1
    assert c["intra_collision"] == 0


def test_self_call_to_a_method_is_sound():
    """The receiver is pinned by the language, so this is a real edge."""
    c = _c("class A:\n    def foo(self):\n        pass\n\n    def bar(self):\n        self.foo()\n")
    assert c["intra_self_method"] == 1
    assert c["intra_other_method"] == 0


def test_other_receiver_to_a_method_is_type_dependent():
    c = _c("class A:\n    def foo(self):\n        pass\n\ndef caller(x):\n    x.foo()\n")
    assert c["intra_other_method"] == 1
    assert c["intra_self_method"] == 0


def test_attribute_matching_a_module_function_is_a_collision():
    """`items.append()` must not resolve to a module-level helper named `append`.

    An attribute never binds to a module-level def, so agreement is a name clash. This
    is the one stratum that is wrong under every labelling rule, which is why it is
    excluded from the upper bound as well as the lower one.
    """
    c = _c("def append(x):\n    pass\n\ndef caller(items):\n    items.append(1)\n")
    assert c["intra_collision"] == 1
    assert c["intra_bare_name"] == 0
    r = rates(c)
    assert r["precision_static"] == 0.0
    assert r["precision_dispatch"] == 0.0, "a collision is not credited by the upper bound"


def test_a_call_returning_a_callable_produces_no_edge():
    """`f()()` -- the builder cannot name the callee, so the call is invisible."""
    c = _c("def caller(f):\n    f()()\n")
    assert c["miss"] >= 1
    assert c["miss_call_result"] == 1


def test_external_calls_are_not_intra_module_claims():
    c = _c("def caller():\n    json.dumps({})\n")
    assert c["edge_external"] == 1
    assert c["edge_intra"] == 0


def test_bounds_order_and_recall_definition():
    src = ("def helper():\n    pass\n\n"
           "class A:\n    def foo(self):\n        self.foo()\n\n"
           "def caller(x):\n    helper()\n    x.foo()\n")
    r = rates(_c(src))
    assert 0.0 <= r["precision_static"] <= r["precision_dispatch"] <= 1.0
    assert r["recall"] == r["edges"] / r["calls"]
