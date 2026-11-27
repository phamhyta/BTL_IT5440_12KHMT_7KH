"""One provider-agnostic surface for every LLM call.

``Backbone`` is the interface the reconstruction and regeneration (E_reg)
code program against, so the rest of the system never imports a vendor SDK and
is fully testable offline with :class:`FakeBackbone`.

  * :class:`LiteLLMBackbone` -- API (OpenAI/Anthropic/DeepSeek) AND local models
    (vLLM/Ollama via an OpenAI-compatible ``api_base``) through one ``litellm`` call.
  * :class:`FakeBackbone`    -- deterministic canned responses for tests.

Wrap any backbone in :class:`~specmirror.llm.cache.CachingBackbone` to make the
protocol re-runnable and deterministic (reconstruction runs once per
(model, prompt, seed); expert/metric re-runs are then free).
"""

from __future__ import annotations

import abc
from typing import Callable, Optional


class Backbone(abc.ABC):
    @abc.abstractmethod
    def complete(
        self,
        prompt: str,
        *,
        system: Optional[str] = None,
        temperature: float = 0.0,
        seed: Optional[int] = None,
        model: Optional[str] = None,
    ) -> str:
        """Return the model's text completion for ``prompt``."""


class FakeBackbone(Backbone):
    """A deterministic backbone for tests/offline development.

    ``responder`` maps a prompt string to a canned response string.
    """

    def __init__(self, responder: Callable[[str], str]):
        self._responder = responder

    def complete(
        self,
        prompt: str,
        *,
        system: Optional[str] = None,
        temperature: float = 0.0,
        seed: Optional[int] = None,
        model: Optional[str] = None,
    ) -> str:
        return self._responder(prompt)


class LiteLLMBackbone(Backbone):
    """A litellm-backed backbone covering API and local OpenAI-compatible servers."""

    def __init__(
        self,
        model: str,
        api_base: Optional[str] = None,
        api_key: Optional[str] = None,
        max_tokens: int = 4096,
    ):
        import litellm  # lazy import so the package installs without the `llm` extra

        litellm.drop_params = True  # silently drop params a provider doesn't support
        litellm.suppress_debug_info = True
        self._litellm = litellm
        self.model = model
        self.api_base = api_base
        self.api_key = api_key
        self.max_tokens = max_tokens
        # live-usage accounting (cached calls never reach here)
        self.calls = 0
        self.in_tokens = 0
        self.out_tokens = 0
        self.total_cost = 0.0

    def complete(
        self,
        prompt: str,
        *,
        system: Optional[str] = None,
        temperature: float = 0.0,
        seed: Optional[int] = None,
        model: Optional[str] = None,
    ) -> str:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        kwargs: dict = {
            "model": model or self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": self.max_tokens,  # avoid low provider defaults truncating JSON
            "num_retries": 2,  # ride out transient provider errors
        }
        if seed is not None and seed >= 1:
            kwargs["seed"] = seed  # many OpenRouter providers require seed >= 1
        if self.api_base:
            kwargs["api_base"] = self.api_base
        if self.api_key:
            kwargs["api_key"] = self.api_key
        resp = self._litellm.completion(**kwargs)
        self.calls += 1
        try:
            self.in_tokens += int(resp.usage.prompt_tokens or 0)
            self.out_tokens += int(resp.usage.completion_tokens or 0)
        except Exception:
            pass
        try:
            self.total_cost += float(self._litellm.completion_cost(completion_response=resp) or 0.0)
        except Exception:
            pass
        return resp.choices[0].message.content or ""
