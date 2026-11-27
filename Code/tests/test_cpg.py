"""CPG construction: nodes, CALLS edges, and reachability (basis for E_arch)."""

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

import networkx as nx

from specmirror.cpg.builder import build_cpg, call_edges, contains_edges

# handler -> repo -> db  (the "all DB access flows through the repository layer"
# architecture decision holds); bad_handler -> db is a direct bypass.
SRC = """
def db():
    return 1


def repo():
    return db()


def handler():
    return repo()


def bad_handler():
    return db()
"""


def test_definition_nodes():
    g = build_cpg(SRC, module="m")
    assert g.nodes["m.handler"]["type"] == "function"
    assert g.nodes["m.db"]["lineno"] == 2
    assert ("m", "m.handler") in contains_edges(g)


def test_call_edges():
    g = build_cpg(SRC, module="m")
    edges = set(call_edges(g))
    assert ("m.handler", "m.repo") in edges
    assert ("m.repo", "m.db") in edges
    assert ("m.bad_handler", "m.db") in edges
    # handler does NOT call db directly -- only via the repository layer
    assert ("m.handler", "m.db") not in edges


def test_reachability_via_layer():
    g = build_cpg(SRC, module="m")
    cg = nx.DiGraph(call_edges(g))
    assert nx.has_path(cg, "m.handler", "m.db")  # reachable through repo
    # the architecture invariant E_arch will check the *direct* forbidden edge,
    # which bad_handler violates and handler does not.


def test_method_and_class_nodes():
    src = "class Service:\n    def run(self):\n        return helper()\n\n\ndef helper():\n    return 1\n"
    g = build_cpg(src, module="m")
    assert g.nodes["m.Service"]["type"] == "class"
    assert g.nodes["m.Service.run"]["type"] == "method"
    assert ("m.Service.run", "m.helper") in set(call_edges(g))
