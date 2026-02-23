from __future__ import annotations

from pathlib import Path
from typing import Any


class ChromaVectorStore:
    def __init__(self, *, persist_dir: Path, collection_name: str, telemetry: bool) -> None:
        try:
            import chromadb
            from chromadb.config import Settings
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError("chromadb is required for chroma backend") from exc
        client = chromadb.PersistentClient(
            path=str(persist_dir), settings=Settings(anonymized_telemetry=telemetry)
        )
        self._collection = client.get_or_create_collection(name=collection_name)

    def upsert(
        self,
        ids: list[str],
        vectors: list[list[float]],
        metadatas: list[dict[str, object]],
        documents: list[str],
    ) -> None:
        self._collection.upsert(ids=ids, embeddings=vectors, metadatas=metadatas, documents=documents)

    def query(self, vector: list[float], top_k: int) -> dict[str, Any]:
        result = self._collection.query(query_embeddings=[vector], n_results=top_k)
        return dict(result)

    def stats(self) -> dict[str, Any]:
        return {"backend": "chroma", "count": self._collection.count()}
