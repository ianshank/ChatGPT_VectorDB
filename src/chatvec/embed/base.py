from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol


class EmbeddingProvider(Protocol):
    name: str
    dim: int

    def embed_texts(self, texts: Sequence[str]) -> list[list[float]]:
        """Return embedding vectors aligned to inputs."""
