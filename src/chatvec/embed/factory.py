from __future__ import annotations

from chatvec.config import EmbedConfig
from chatvec.embed.base import EmbeddingProvider
from chatvec.embed.local_st import LocalSentenceTransformerProvider
from chatvec.embed.stub import StubEmbeddingProvider


def make_embedder(config: EmbedConfig) -> EmbeddingProvider:
    if config.provider == "stub":
        return StubEmbeddingProvider()
    if config.provider == "local_st":
        return LocalSentenceTransformerProvider(config.local_st.model_name, config.normalize)
    raise ValueError(f"Unsupported embed provider: {config.provider}")
