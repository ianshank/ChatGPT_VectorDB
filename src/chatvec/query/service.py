from __future__ import annotations

from chatvec.embed.base import EmbeddingProvider
from chatvec.store.base import VectorStore


class QueryService:
    def __init__(self, *, embedder: EmbeddingProvider, store: VectorStore, top_k_default: int) -> None:
        if top_k_default <= 0:
            raise ValueError("top_k_default must be a positive integer")
        self._embedder = embedder
        self._store = store
        self._top_k_default = top_k_default

    def query(self, text: str, top_k: int | None = None) -> dict[str, object]:
        query_top_k = top_k if top_k and top_k > 0 else self._top_k_default
        vectors = self._embedder.embed_texts([text])
        if not vectors:
            raise ValueError("Embedding provider returned no vectors for query text")
        return self._store.query(vectors[0], query_top_k)
