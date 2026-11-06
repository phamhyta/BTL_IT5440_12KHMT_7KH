"""Architecture-invariant DSL over the code property graph (the E_arch substrate).

An invariant is a small dict the reconstruction emits as ``clause.payload['invariant']``:

    {"kind": "forbidden_edge",    "src": "handler", "dst": "db"}
    {"kind": "required_layering", "src": "handler", "dst": "db", "via": "repo"}
    {"kind": "unreachable",       "src": "view",    "dst": "orm"}

Checked by traversal over the CALLS subgraph. Endpoints are matched by node
*name* (so 'db' matches node 'm.db'). If an endpoint cannot be located the
verdict is ``unverifiable`` -- the graph is approximate, and E_arch abstains
rather than guesses (it is the least reliable expert and is never trusted
unaided; overlapping routing corroborates it with execution).
"""

from __future__ import annotations

import networkx as nx

from specmirror.cpg.builder import call_edges
from specmirror.types import NativeVerdict

VALID_KINDS = frozenset({"forbidden_edge", "required_layering", "unreachable"})


def nodes_named(g: nx.MultiDiGraph, name) -> list[str]:
    if not name:
        return []
    return [n for n, d in g.nodes(data=True) if d.get("name") == name]


def _call_digraph(g: nx.MultiDiGraph) -> nx.DiGraph:
    return nx.DiGraph(call_edges(g))


def check_invariant(g: nx.MultiDiGraph, inv: dict) -> NativeVerdict:
    """Return holds / violated / unverifiable for one invariant against the CPG."""
    kind = inv.get("kind")
    if kind not in VALID_KINDS:
        return NativeVerdict.UNVERIFIABLE

    src = nodes_named(g, inv.get("src"))
    dst = nodes_named(g, inv.get("dst"))
    if not src or not dst:
        return NativeVerdict.UNVERIFIABLE  # can't locate endpoints -> abstain

    call = _call_digraph(g)
    for n in src + dst:
        if n not in call:
            call.add_node(n)

    if kind == "forbidden_edge":
        violated = any(call.has_edge(s, d) for s in src for d in dst)
        return NativeVerdict.VIOLATED if violated else NativeVerdict.HOLDS

    if kind == "unreachable":
        violated = any(nx.has_path(call, s, d) for s in src for d in dst)
        return NativeVerdict.VIOLATED if violated else NativeVerdict.HOLDS

    if kind == "required_layering":
        via = nodes_named(g, inv.get("via"))
        if not via:
            return NativeVerdict.UNVERIFIABLE
        bypass = call.copy()
        bypass.remove_nodes_from(via)
        # violated iff src can still reach dst WITHOUT going through the via layer
        violated = any(
            s in bypass and d in bypass and nx.has_path(bypass, s, d)
            for s in src
            for d in dst
        )
        return NativeVerdict.VIOLATED if violated else NativeVerdict.HOLDS

    return NativeVerdict.UNVERIFIABLE
