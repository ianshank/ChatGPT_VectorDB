from __future__ import annotations

from collections.abc import Sequence

import pytest

from chatvec.embed.stub import StubEmbeddingProvider
from chatvec.query.service import QueryService
from chatvec.store.memory_store import MemoryVectorStore


class _EmptyEmbedder:
    name = "empty"
    dim = 0

    def embed_texts(self, texts: Sequence[str]) -> list[list[float]]:
        return []


def test_top_k_default_must_be_positive() -> None:
    with pytest.raises(ValueError):
        QueryService(embedder=StubEmbeddingProvider(), store=MemoryVectorStore(), top_k_default=0)


def test_query_requires_embedding_output() -> None:
    service = QueryService(embedder=_EmptyEmbedder(), store=MemoryVectorStore(), top_k_default=1)
    with pytest.raises(ValueError):
        service.query("hello")
