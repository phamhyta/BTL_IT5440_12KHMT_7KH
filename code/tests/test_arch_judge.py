"""CarefulArchJudge: robust parse of the final VERDICT line."""

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

from specmirror.baselines.arch_judge import CarefulArchJudge
from specmirror.types import NativeVerdict


class _BB:
    def __init__(self, reply):
        self.reply = reply

    def complete(self, prompt, system=None, temperature=0.0, seed=0):
        return self.reply


def test_parse_violated():
    j = CarefulArchJudge(_BB("edges: ...\nVERDICT: VIOLATED"))
    assert j.judge("c", "h", "d", "r") == NativeVerdict.VIOLATED


def test_parse_clean():
    j = CarefulArchJudge(_BB("edges: ...\nVERDICT: CLEAN"))
    assert j.judge("c", "h", "d", "r") == NativeVerdict.HOLDS


def test_last_verdict_line_decides():
    # an earlier mention of VIOLATED in the reasoning must not flip a CLEAN verdict
    j = CarefulArchJudge(_BB("I checked if it is VIOLATED; it is not.\nVERDICT: CLEAN"))
    assert j.judge("c", "h", "d", "r") == NativeVerdict.HOLDS
