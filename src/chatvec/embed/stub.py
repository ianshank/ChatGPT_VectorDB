from __future__ import annotations

import hashlib
from collections.abc import Sequence


class StubEmbeddingProvider:
    name = "stub"

    def __init__(self, dim: int = 16) -> None:
        self.dim = dim

    def embed_texts(self, texts: Sequence[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        for text in texts:
            digest = hashlib.sha256(text.encode("utf-8")).digest()
            vector = [float(digest[i % len(digest)]) / 255.0 for i in range(self.dim)]
            vectors.append(vector)
        return vectors
