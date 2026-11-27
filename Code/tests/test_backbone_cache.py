"""The LLM cache serves repeat calls from disk and keys on the seed."""

from specmirror.llm.backbone import FakeBackbone
from specmirror.llm.cache import CachingBackbone


def test_cache_hit_avoids_second_call(tmp_path):
    calls = {"n": 0}

    def responder(prompt: str) -> str:
        calls["n"] += 1
        return "OUT:" + prompt

    bb = CachingBackbone(FakeBackbone(responder), tmp_path / "c")
    a = bb.complete("hello", seed=1)
    b = bb.complete("hello", seed=1)
    assert a == b == "OUT:hello"
    assert calls["n"] == 1  # second call served from cache


def test_cache_keys_on_seed(tmp_path):
    calls = {"n": 0}

    def responder(prompt: str) -> str:
        calls["n"] += 1
        return f"OUT:{calls['n']}"

    bb = CachingBackbone(FakeBackbone(responder), tmp_path / "c")
    bb.complete("hello", seed=1)
    bb.complete("hello", seed=2)  # different seed -> distinct cache entry
    assert calls["n"] == 2
