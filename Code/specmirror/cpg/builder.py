"""A minimal code property graph from Python source via ``ast`` + ``networkx``.

Nodes: module / function / method / class / import / external. Edges:
CONTAINS (module->class->method, module->function), IMPORTS, CALLS (intra-module,
best-effort name resolution). Each definition node carries a ``lineno`` so a
clause anchor round-trips to a graph node.

This graph is *approximate* exactly where Python is dynamic (attribute calls,
reflection, dynamic dispatch) -- which is why the architecture expert E_arch is
the least reliable (largest eps_arch) and is never trusted unaided (it requires
corroboration via overlapping routing). The invariant DSL in ``cpg/invariants.py``
queries this graph.
"""

from __future__ import annotations

import ast

import networkx as nx


def _call_name(func: ast.expr) -> str | None:
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        return func.attr
    return None


def _add_calls(g: nx.MultiDiGraph, body: list[ast.stmt], src_id: str, defs: dict[str, str]) -> None:
    for sub in ast.walk(ast.Module(body=body, type_ignores=[])):
        if isinstance(sub, ast.Call):
            name = _call_name(sub.func)
            if name is None:
                continue
            dst = defs.get(name)
            if dst is None:
                dst = f"ext:{name}"
                if dst not in g:
                    g.add_node(dst, type="external", name=name)
            g.add_edge(src_id, dst, type="CALLS", lineno=getattr(sub, "lineno", None))


def build_cpg(source: str, module: str = "m") -> nx.MultiDiGraph:
    """Build the CPG of a single Python source string."""
    tree = ast.parse(source)
    g = nx.MultiDiGraph()
    g.add_node(module, type="module", name=module, lineno=0)

    defs: dict[str, str] = {}  # simple name -> node id (first definition wins)

    # pass 1: definitions + imports
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            nid = f"{module}.{node.name}"
            g.add_node(nid, type="function", name=node.name, lineno=node.lineno)
            g.add_edge(module, nid, type="CONTAINS")
            defs.setdefault(node.name, nid)
        elif isinstance(node, ast.ClassDef):
            cid = f"{module}.{node.name}"
            g.add_node(cid, type="class", name=node.name, lineno=node.lineno)
            g.add_edge(module, cid, type="CONTAINS")
            defs.setdefault(node.name, cid)
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    mid = f"{cid}.{item.name}"
                    g.add_node(mid, type="method", name=item.name, lineno=item.lineno)
                    g.add_edge(cid, mid, type="CONTAINS")
                    defs.setdefault(item.name, mid)
        elif isinstance(node, ast.Import):
            for a in node.names:
                iid = f"import:{a.name}"
                g.add_node(iid, type="import", name=a.name)
                g.add_edge(module, iid, type="IMPORTS")
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            for a in node.names:
                iid = f"import:{mod}.{a.name}" if mod else f"import:{a.name}"
                g.add_node(iid, type="import", name=a.name)
                g.add_edge(module, iid, type="IMPORTS")

    # pass 2: CALLS edges from each def body
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            _add_calls(g, node.body, f"{module}.{node.name}", defs)
        elif isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    _add_calls(g, item.body, f"{module}.{node.name}.{item.name}", defs)

    return g


def _edges_of(g: nx.MultiDiGraph, etype: str) -> list[tuple[str, str]]:
    return [(u, v) for u, v, d in g.edges(data=True) if d.get("type") == etype]


def call_edges(g: nx.MultiDiGraph) -> list[tuple[str, str]]:
    return _edges_of(g, "CALLS")


def contains_edges(g: nx.MultiDiGraph) -> list[tuple[str, str]]:
    return _edges_of(g, "CONTAINS")


def import_edges(g: nx.MultiDiGraph) -> list[tuple[str, str]]:
    return _edges_of(g, "IMPORTS")
