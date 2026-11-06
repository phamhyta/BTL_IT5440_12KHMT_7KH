"""Code property graph (ast + networkx) for the architecture expert."""

from specmirror.cpg.builder import build_cpg, call_edges, contains_edges, import_edges

__all__ = ["build_cpg", "call_edges", "contains_edges", "import_edges"]
