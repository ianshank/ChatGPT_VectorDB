from __future__ import annotations

from collections.abc import Sequence


class LocalSentenceTransformerProvider:
    name = "local_st"

    def __init__(self, model_name: str, normalize: bool) -> None:
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError("sentence-transformers is required for local_st provider") from exc
        self._model = SentenceTransformer(model_name)
        sample = self._model.encode(["dimension probe"], normalize_embeddings=normalize)
        self.dim = len(sample[0])
        self._normalize = normalize

    def embed_texts(self, texts: Sequence[str]) -> list[list[float]]:
        encoded = self._model.encode(list(texts), normalize_embeddings=self._normalize).tolist()
        return [list(map(float, row)) for row in encoded]
