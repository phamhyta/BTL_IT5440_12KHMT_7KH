"""Reconstruction-seed study: resampling the reconstruction must not touch the main store."""

from __future__ import annotations

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

import inspect

from specmirror.harness.run_rq1_full import _store, run
from specmirror.reconstruction.lift import lift


def test_default_is_the_main_sample():
    """Defaults must stay temperature 0 / seed 0, the setting of the main experiments."""
    assert inspect.signature(lift).parameters["temperature"].default == 0.0
    assert inspect.signature(lift).parameters["seed"].default == 0
    p = inspect.signature(run).parameters
    assert p["recon_temperature"].default == 0.0
    assert p["recon_seed"].default == 0


def test_main_store_paths_at_the_defaults():
    assert _store("humaneval_plus") == _store("humaneval_plus", 0.0, 0)
    assert str(_store("humaneval_plus")).endswith("rq1_full.jsonl")
    assert str(_store("mbpp_plus")).endswith("rq1_full_mbpp_plus.jsonl")


def test_every_resampled_run_gets_its_own_store():
    """A variance sweep must never append into the main store."""
    main = _store("humaneval_plus")
    paths = {_store("humaneval_plus", 0.2, s) for s in range(1, 6)}
    assert main not in paths
    assert len(paths) == 5, "each seed needs a distinct store or the samples pool"


def test_corpus_and_sample_suffixes_compose():
    p = str(_store("humaneval_plus_nodoc", 0.2, 2))
    assert "humaneval_plus_nodoc" in p and "t0.2_s2" in p


def test_lift_passes_temperature_to_the_backbone():
    seen = {}

    class FakeBackbone:
        def complete(self, prompt, *, system=None, temperature=0.0, seed=0, model=None):
            seen.update(temperature=temperature, seed=seed)
            return '{"implied_prompt": "x", "clauses": []}'

    class U:
        code = "def f():\n    pass\n"
        unit_id = "u"

    implied, clauses = lift(U(), FakeBackbone(), seed=7, temperature=0.2)
    assert seen == {"temperature": 0.2, "seed": 7}
    assert implied == "x" and clauses == []


def test_lift_defaults_reach_the_backbone_as_temperature_zero():
    seen = {}

    class FakeBackbone:
        def complete(self, prompt, *, system=None, temperature=0.0, seed=0, model=None):
            seen.update(temperature=temperature, seed=seed)
            return '{"implied_prompt": "", "clauses": []}'

    class U:
        code = "def f():\n    pass\n"
        unit_id = "u"

    lift(U(), FakeBackbone())
    assert seen == {"temperature": 0.0, "seed": 0}
