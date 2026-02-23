from __future__ import annotations

from typing import Any, Protocol


class VectorStore(Protocol):
    def upsert(
        self,
        ids: list[str],
        vectors: list[list[float]],
        metadatas: list[dict[str, object]],
        documents: list[str],
    ) -> None: ...

    def query(self, vector: list[float], top_k: int) -> dict[str, Any]: ...

    def stats(self) -> dict[str, Any]: ...
