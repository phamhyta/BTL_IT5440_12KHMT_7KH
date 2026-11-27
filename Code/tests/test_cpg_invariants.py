"""Graph-invariant checks (forbidden edge / required layering / unreachable)."""

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

from specmirror.cpg.builder import build_cpg
from specmirror.cpg.invariants import check_invariant
from specmirror.types import NativeVerdict

# handler -> repo -> db  (layered, compliant)
COMPLIANT = "def db():\n    return 1\n\n\ndef repo():\n    return db()\n\n\ndef handler():\n    return repo()\n"
# handler -> db  (direct bypass of the repository layer)
BYPASS = "def db():\n    return 1\n\n\ndef repo():\n    return db()\n\n\ndef handler():\n    return db()\n"

FORBIDDEN = {"kind": "forbidden_edge", "src": "handler", "dst": "db"}
LAYERING = {"kind": "required_layering", "src": "handler", "dst": "db", "via": "repo"}


def test_forbidden_edge_holds_when_layered():
    assert check_invariant(build_cpg(COMPLIANT), FORBIDDEN) == NativeVerdict.HOLDS


def test_forbidden_edge_violated_on_bypass():
    assert check_invariant(build_cpg(BYPASS), FORBIDDEN) == NativeVerdict.VIOLATED


def test_required_layering_holds_when_layered():
    assert check_invariant(build_cpg(COMPLIANT), LAYERING) == NativeVerdict.HOLDS


def test_required_layering_violated_on_bypass():
    assert check_invariant(build_cpg(BYPASS), LAYERING) == NativeVerdict.VIOLATED


def test_unknown_endpoint_is_unverifiable():
    inv = {"kind": "forbidden_edge", "src": "handler", "dst": "nonexistent"}
    assert check_invariant(build_cpg(COMPLIANT), inv) == NativeVerdict.UNVERIFIABLE


def test_unreachable_violated_when_reachable():
    inv = {"kind": "unreachable", "src": "handler", "dst": "db"}
    # db IS reachable from handler (via repo), so the 'unreachable' invariant fails
    assert check_invariant(build_cpg(COMPLIANT), inv) == NativeVerdict.VIOLATED


def test_unknown_kind_is_unverifiable():
    assert check_invariant(build_cpg(COMPLIANT), {"kind": "weird"}) == NativeVerdict.UNVERIFIABLE
