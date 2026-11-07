"""LLM backbone abstraction (reconstruction + regeneration) over API and local models."""

from specmirror.llm.backbone import Backbone, FakeBackbone, LiteLLMBackbone
from specmirror.llm.cache import CachingBackbone

__all__ = ["Backbone", "FakeBackbone", "LiteLLMBackbone", "CachingBackbone"]
