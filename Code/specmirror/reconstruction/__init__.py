"""Implied-intent reconstruction (code -> implied prompt + de-facto clauses)."""

from specmirror.reconstruction.lift import lift, parse_clauses
from specmirror.reconstruction.ontology import check_type_for

__all__ = ["lift", "parse_clauses", "check_type_for"]
