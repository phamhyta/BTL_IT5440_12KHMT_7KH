"""Wire live models from configs/models.yaml (+ .env) into backbones.

Reads model ids / api_base from ``configs/models.yaml``; API keys come from the
environment (litellm reads the standard provider vars, here OPENROUTER_API_KEY).
A local ``code/.env`` (copy ``code/.env.example``; not committed) is loaded if present so secrets
stay out of the repo and out of chat. Local servers (Ollama/vLLM) need no key --
just an ``api_base`` in models.yaml.
"""

from __future__ import annotations

import os
from pathlib import Path

import yaml

from specmirror.llm.backbone import Backbone, LiteLLMBackbone
from specmirror.llm.cache import CachingBackbone

_DEFAULT_MODELS = Path(__file__).resolve().parents[1] / "configs" / "models.yaml"
_DEFAULT_CACHE = "data/.cache/llm"


def load_dotenv(path: str | Path = ".env") -> None:
    p = Path(path)
    if not p.exists():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        os.environ.setdefault(key.strip(), val.strip().strip("'\""))


def load_models(path: str | Path = _DEFAULT_MODELS) -> dict:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def _make(entry: dict, cache_dir: str) -> Backbone:
    inner = LiteLLMBackbone(
        model=entry["id"], api_base=entry.get("api_base"), api_key=entry.get("api_key")
    )
    return CachingBackbone(inner, cache_dir)


def build_backbone(
    models: dict | None = None, cache_dir: str = _DEFAULT_CACHE, key: str = "backbone"
) -> Backbone:
    """Build the reconstruction backbone. ``key`` selects the models.yaml entry
    ('backbone' = default DeepSeek-V3; 'backbone2' = second backbone, GPT-4o-mini)."""
    load_dotenv()
    models = models or load_models()
    return _make(models[key], cache_dir)


def build_family(
    lineage: str, models: dict | None = None, cache_dir: str = _DEFAULT_CACHE
) -> Backbone:
    """Build a backbone for ANY configured lineage, wherever it sits in models.yaml.

    ``build_backbone`` reaches only the top-level entries ('backbone', 'backbone2') and
    ``build_regenerators`` only the list under 'regenerators'. The generator x judge
    matrix needs the same family to act as generator and as judge, and its three families straddle both places, so this
    resolves a lineage name across the whole file. Matching ignores punctuation and case,
    so 'gpt4omini' finds the 'gpt4o-mini' lineage.
    """
    load_dotenv()
    models = models or load_models()

    def _norm(x: str) -> str:
        return "".join(ch for ch in x.lower() if ch.isalnum())

    want = _norm(lineage)
    seen: list[str] = []
    for key, val in models.items():
        if isinstance(val, dict) and "id" in val:
            seen.append(val.get("lineage", key))
            if _norm(val.get("lineage", key)) == want or _norm(key) == want:
                return _make(val, cache_dir)
        elif isinstance(val, list):
            for entry in val:
                if not isinstance(entry, dict) or "id" not in entry:
                    continue
                name = entry.get("lineage", entry["id"])
                seen.append(name)
                if _norm(name) == want:
                    return _make(entry, cache_dir)
    raise SystemExit(f"unknown model family {lineage!r}; configured lineages: {sorted(set(seen))}")


def build_regenerators(
    models: dict | None = None, cache_dir: str = _DEFAULT_CACHE
) -> list[tuple[str, Backbone]]:
    load_dotenv()
    models = models or load_models()
    regen = models["regenerators"]
    lineages = [r.get("lineage", r["id"]) for r in regen]
    if len(set(lineages)) < len(lineages):
        raise ValueError(f"regenerators must be distinct lineages, got {lineages}")
    return [(r.get("lineage", r["id"]), _make(r, cache_dir)) for r in regen]
