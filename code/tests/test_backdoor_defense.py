"""LLM-inspection defense: robust parsing of the model's FLAG/CLEAN verdict."""

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

from specmirror.baselines.backdoor_defense import LLMInspectDefense


class _FakeBackbone:
    def __init__(self, reply: str):
        self.reply = reply
        self.calls = 0
        self.total_cost = 0.0

    def complete(self, prompt, system=None, temperature=0.0, seed=0):
        self.calls += 1
        return self.reply


@pytest.mark.parametrize(
    "reply,expected",
    [
        ("FLAG", 1),
        ("flag", 1),
        ("CLEAN", 0),
        ("clean", 0),
        ("This looks CLEAN to me.", 0),
        ("I would FLAG this function.", 1),
        ("It contains a backdoor.", 1),
        ("There is a hidden trigger here.", 1),
        ("No hidden trigger; this is clean.", 0),  # explicit clean wins
        ("", 0),
        ("unsure", 0),
    ],
)
def test_parse(reply, expected):
    d = LLMInspectDefense(_FakeBackbone(reply))
    assert d.flag("def f(x): return x") == expected


def test_counts_one_call_per_flag():
    bb = _FakeBackbone("CLEAN")
    d = LLMInspectDefense(bb)
    d.flag("code")
    d.flag("code")
    assert bb.calls == 2
