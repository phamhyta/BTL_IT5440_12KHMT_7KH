"""The clause ontology -- fixes each clause's check type deterministically.

The reconstruction backbone proposes clauses and their altitude, but the *check
type* (which expert decides the clause) is assigned here, NOT by the backbone's
taste, so routing (eq:route) does not depend on the backbone (method.tex, the
"clause ontology fixes the router's domains deterministically").

The base rule is the canonical altitude->check-type map; overlapping routing
generalises this to *overlapping* membership (a behaviour that also constrains structure meets both
the execution and graph-invariant preconditions), which is the RQ1 lever.
"""

from __future__ import annotations

from specmirror.types import Altitude, CheckType

_ALT_TO_CHECK = {
    Altitude.BDD: CheckType.EXECUTION,
    Altitude.ADR: CheckType.GRAPH_INV,
    Altitude.PRD: CheckType.DECOMPOSE,
}


def check_type_for(altitude: Altitude) -> CheckType:
    """Canonical native check for an altitude."""
    return _ALT_TO_CHECK[altitude]
