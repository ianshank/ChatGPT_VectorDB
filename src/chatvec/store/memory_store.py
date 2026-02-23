from __future__ import annotations

import math
from typing import Any


class MemoryVectorStore:
    def __init__(self) -> None:
        self._rows: dict[str, tuple[list[float], dict[str, object], str]] = {}

    def upsert(
        self,
        ids: list[str],
        vectors: list[list[float]],
        metadatas: list[dict[str, object]],
        documents: list[str],
    ) -> None:
        for idx, chunk_id in enumerate(ids):
            self._rows[chunk_id] = (vectors[idx], metadatas[idx], documents[idx])

    def query(self, vector: list[float], top_k: int) -> dict[str, Any]:
        scored: list[tuple[float, str]] = []
        for chunk_id, row in self._rows.items():
            score = _cosine(vector, row[0])
            scored.append((score, chunk_id))
        scored.sort(reverse=True, key=lambda item: item[0])
        selected = scored[:top_k]
        return {
            "ids": [[chunk_id for _, chunk_id in selected]],
            "documents": [[self._rows[chunk_id][2] for _, chunk_id in selected]],
            "metadatas": [[self._rows[chunk_id][1] for _, chunk_id in selected]],
            "scores": [[score for score, _ in selected]],
        }

    def stats(self) -> dict[str, Any]:
        return {"backend": "memory", "count": len(self._rows)}


def _cosine(left: list[float], right: list[float]) -> float:
    dot = sum(a * b for a, b in zip(left, right, strict=False))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return dot / (left_norm * right_norm)
