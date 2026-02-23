from __future__ import annotations

from chatvec.embed.base import EmbeddingProvider
from chatvec.store.base import VectorStore


class QueryService:
    def __init__(self, *, embedder: EmbeddingProvider, store: VectorStore, top_k_default: int) -> None:
        self._embedder = embedder
        self._store = store
        self._top_k_default = top_k_default

    def query(self, text: str, top_k: int | None = None) -> dict[str, object]:
        query_top_k = top_k if top_k and top_k > 0 else self._top_k_default
        vector = self._embedder.embed_texts([text])[0]
        return self._store.query(vector, query_top_k)
