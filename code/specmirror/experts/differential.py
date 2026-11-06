"""Differential testing via regeneration -- raise functional violation-catch.

The execution expert replays one reconstructed acceptance test, which under-exercises
subtle bugs (measured VC ~0.49). This module reuses the same K independent regenerations as a
behavioural oracle: run the audited function and the K regenerations on fuzzed inputs,
and flag the unit if the audited output disagrees with a majority of the regenerations on
any input. The regenerations implement the reconstructed intent, so a subtle bug in the
audited code (wrong on some input) surfaces as a disagreement -- no curated oracle, no
LLM judge. Grounding-pure: comparison is by execution.
"""

from __future__ import annotations

import ast
import signal
from collections import Counter
from dataclasses import dataclass
from typing import Optional

_ERR = object()


@dataclass
class DiffResult:
    """How many fuzzed inputs the audited output disagreed with the regen majority on."""
    disagreements: int
    tested: int
    evidence: Optional[tuple] = None

    def flagged(self, threshold: int = 1) -> bool:
        return self.disagreements >= threshold

    def __bool__(self) -> bool:
        return self.disagreements >= 1

_POOL = {
    "int": [0, 1, -1, 2, 5, 10, -3, 100],
    "list": [[], [1], [1, 2, 3], [3, 1, 2], [0, 0], [-1, 5, 2], [2, 2, 2]],
    "str": ["", "a", "abc", "aba", "Hello", "racecar", "AB12"],
    "float": [0.0, 1.5, -1.0, 2.5],
    "bool": [True, False],
}
_ORDER = ["list", "int", "str", "float", "bool"]


class _Timeout(Exception):
    pass


def _arity(code: str, func: str) -> Optional[int]:
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return None
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == func:
            a = node.args
            if a.vararg or a.kwarg:
                return None
            return len(a.args)
    return None


def _fuzz_inputs(n_params: int, seed: int = 0, max_inputs: int = 40) -> list[tuple]:
    import random as _random
    rng = _random.Random(seed)
    flat = [(t, v) for t in _ORDER for v in _POOL[t]]
    out, seen = [], set()
    for _ in range(max_inputs * 4):
        args = tuple(rng.choice(flat)[1] for _ in range(n_params))
        key = repr(args)
        if key not in seen:
            seen.add(key)
            out.append(args)
        if len(out) >= max_inputs:
            break
    return out


def _call(code: str, func: str, args: tuple, timeout_s: int = 2):
    def _handler(signum, frame):
        raise _Timeout()
    ns: dict = {}
    old = signal.signal(signal.SIGALRM, _handler)
    try:
        signal.alarm(timeout_s)
        exec(compile(code, "<diff>", "exec"), ns)
        fn = ns.get(func)
        if fn is None:
            return _ERR
        return ns[func](*args)
    except BaseException:
        return _ERR
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old)


def differential_test(audited: str, regens: list[str], func: str, *, seed: int = 0, max_inputs: int = 40) -> DiffResult:
    """Count fuzzed inputs where the audited output disagrees with the regeneration
    majority. Returns a :class:`DiffResult`; threshold it with ``.flagged(k)``.
    """
    regens = [r for r in regens if r and r.strip()]
    n = _arity(audited, func)
    if n is None or n == 0 or len(regens) < 2:
        return DiffResult(0, 0)
    need = len(regens) // 2 + 1  # strict majority of the regenerations
    disagreements, tested, ev = 0, 0, None
    for args in _fuzz_inputs(n, seed=seed, max_inputs=max_inputs):
        av = _call(audited, func, args)
        if av is _ERR:
            continue
        rvs = [_call(r, func, args) for r in regens]
        reprs = [repr(v) for v in rvs if v is not _ERR]
        if len(reprs) < need:
            continue
        tested += 1
        maj_repr, cnt = Counter(reprs).most_common(1)[0]
        if cnt >= need and repr(av) != maj_repr:
            disagreements += 1
            if ev is None:
                ev = (args, av, maj_repr)
    return DiffResult(disagreements, tested, ev)
