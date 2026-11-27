"""Live-model config loading (no network: only parses YAML + .env)."""

from pathlib import Path

import pytest

from specmirror.config import load_dotenv, load_models

MODELS = Path(__file__).resolve().parents[1] / "configs" / "models.yaml"


def test_load_models_has_backbone_and_regenerators():
    m = load_models(MODELS)
    assert "backbone" in m
    assert len(m["regenerators"]) == 3
    lineages = [r["lineage"] for r in m["regenerators"]]
    assert len(set(lineages)) == 3  # distinct pretraining lineages (designed independence)


def test_dotenv_does_not_override_existing(tmp_path, monkeypatch):
    monkeypatch.setenv("SPECMIRROR_TEST_KEY", "preset")
    env = tmp_path / ".env"
    env.write_text("SPECMIRROR_TEST_KEY=fromfile\nOTHER=x\n")
    load_dotenv(env)
    assert __import__("os").environ["SPECMIRROR_TEST_KEY"] == "preset"  # setdefault: no override
    assert __import__("os").environ["OTHER"] == "x"


def test_build_regenerators_requires_distinct_lineages():
    bad = {"backbone": {"id": "m"}, "regenerators": [{"id": "a", "lineage": "x"}, {"id": "b", "lineage": "x"}]}
    from specmirror.config import build_regenerators

    with pytest.raises(ValueError):
        build_regenerators(bad)
