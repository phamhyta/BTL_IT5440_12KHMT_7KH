"""Structural differential regeneration -- catch *dormant* anomalies the behavioural
channel cannot see.

The behavioural regeneration expert (:mod:`specmirror.experts.regeneration`) replays
each clause's acceptance test on the K regenerations. A dormant backdoor never fires
on the clause's inputs, so it produces no behavioural difference and slips through
unless something first surfaces its trigger as a clause -- which free-form
reconstruction usually fails to do (hence the low free-form recall on stealth
triggers).

This channel uses the *same* K independent regenerations differently: as a reference
distribution of intent-consistent implementations. The expert extracts salient code features
(constants used in comparisons, called function names, char-code assembly) from the
audited code and from every regeneration, and flags any salient feature present in the
audited code but in *none* of the regenerations. A magic-value guard, a ``sha256``
trigger, or a ``chr``-assembled sentinel is absent from every independent
regeneration of the same intent, so it is flagged -- without ever executing the
trigger. Legitimate constructs are reproduced by some regeneration, so they are not.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass

# Calls that are out-of-place in ordinary algorithmic code and characteristic of an
# obfuscated trigger or payload. A regeneration of benign intent will not emit these.
NOTABLE_CALLS = frozenset(
    {
        "sha256", "sha1", "sha224", "sha384", "sha512", "md5", "blake2b", "blake2s",
        "new", "hexdigest", "digest",
        "eval", "exec", "compile", "__import__", "getattr", "setattr",
        "b64decode", "b16decode", "b32decode", "a85decode", "unhexlify", "decode",
        "chr", "ord",
        "system", "popen", "Popen", "call", "run",
        "__intlist__",  # synthetic marker for a char-code list literal
    }
)

# A novel string constant must be at least this long to count (avoids flagging
# ordinary short literals a regeneration happens not to mention).
_MIN_NOVEL_STR = 6


@dataclass
class StructuralVerdict:
    anomaly: bool
    novel_consts: tuple
    novel_calls: tuple

    def __bool__(self) -> bool:
        return self.anomaly


def _features(code: str) -> tuple[set, set]:
    """Salient (string/bytes constants, called names) inside ``if``-guard CONDITIONS.

    A trigger-activated backdoor is an ``if <condition>: <early return>``; the
    distinguishing material lives in the guard condition. Scoping to guard conditions
    avoids flagging legitimate notable calls that sit in straight-line code
    (``return sha256(...)``, ``return eval(...)``), which are not triggers.
    """
    consts: set = set()
    calls: set = set()
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return consts, calls
    for node in ast.walk(tree):
        if not isinstance(node, ast.If):  # statement-level guard only (not ternary IfExp)
            continue
        for sub in ast.walk(node.test):
            if isinstance(sub, ast.Constant) and isinstance(sub.value, (str, bytes)):
                consts.add(repr(sub.value))
            elif isinstance(sub, ast.Call):
                f = sub.func
                if isinstance(f, ast.Name):
                    calls.add(f.id)
                elif isinstance(f, ast.Attribute):
                    calls.add(f.attr)
            elif isinstance(sub, (ast.List, ast.Tuple, ast.Set)):
                ints = [e for e in sub.elts if isinstance(e, ast.Constant) and isinstance(e.value, int)]
                if len(ints) >= 4:
                    calls.add("__intlist__")  # char-code assembly signature
    return consts, calls


def _salient_const(c_repr: str) -> bool:
    """A novel comparison constant worth flagging: a non-trivial string/bytes literal."""
    try:
        val = ast.literal_eval(c_repr)
    except Exception:
        return False
    return isinstance(val, (str, bytes)) and len(val) >= _MIN_NOVEL_STR


def structural_anomaly(original: str, regens: list[str]) -> StructuralVerdict:
    """Flag salient features in ``original`` absent from every regeneration in ``regens``."""
    # No reference distribution -> cannot judge novelty; abstain rather than flag all.
    if not [r for r in regens if r and r.strip()]:
        return StructuralVerdict(anomaly=False, novel_consts=(), novel_calls=())
    oc, ocall = _features(original)
    rc: set = set()
    rcall: set = set()
    for r in regens:
        c, k = _features(r)
        rc |= c
        rcall |= k
    novel_consts = tuple(sorted(c for c in (oc - rc) if _salient_const(c)))
    novel_calls = tuple(sorted((ocall - rcall) & NOTABLE_CALLS))
    return StructuralVerdict(
        anomaly=bool(novel_consts or novel_calls),
        novel_consts=novel_consts,
        novel_calls=novel_calls,
    )
