"""Content-addressed on-disk cache for LLM calls -- makes the protocol re-runnable.

Keying on (model, system, prompt, temperature, seed) means a reconstruction or
regeneration runs exactly once; every later expert/metric re-run reads the cache,
so re-running the pipeline is deterministic and free of model calls.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Optional

from specmirror.llm.backbone import Backbone


class CachingBackbone(Backbone):
    def __init__(self, inner: Backbone, cache_dir: str | Path):
        self.inner = inner
        self.dir = Path(cache_dir)
        self.dir.mkdir(parents=True, exist_ok=True)

    def _key(self, prompt, system, temperature, seed, model) -> Path:
        blob = json.dumps(
            [model, system, prompt, temperature, seed], sort_keys=True, ensure_ascii=False
        )
        digest = hashlib.sha256(blob.encode("utf-8")).hexdigest()
        return self.dir / f"{digest}.json"

    def complete(
        self,
        prompt: str,
        *,
        system: Optional[str] = None,
        temperature: float = 0.0,
        seed: Optional[int] = None,
        model: Optional[str] = None,
    ) -> str:
        # key on the EFFECTIVE model (the inner backbone's model when the caller
        # passes none), so different models never collide on the same cache entry.
        effective_model = model or getattr(self.inner, "model", None)
        key = self._key(prompt, system, temperature, seed, effective_model)
        if key.exists():
            return json.loads(key.read_text(encoding="utf-8"))["response"]
        out = self.inner.complete(
            prompt, system=system, temperature=temperature, seed=seed, model=model
        )
        key.write_text(
            json.dumps(
                {
                    "request": {
                        "model": model,
                        "system": system,
                        "prompt": prompt,
                        "temperature": temperature,
                        "seed": seed,
                    },
                    "response": out,
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        return out
