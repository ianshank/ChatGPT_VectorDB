from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import pytest

from chatvec.config import Settings
from chatvec.embed.stub import StubEmbeddingProvider
from chatvec.ingest.service import IngestService
from chatvec.store.memory_store import MemoryVectorStore
from chatvec.utils.io import ExportArtifact, load_export_artifact


class _BadEmbedder:
    name = "bad"
    dim = 1

    def embed_texts(self, texts: Sequence[str]) -> list[list[float]]:
        return []


def _artifact(tmp_path: Path) -> ExportArtifact:
    export_path = tmp_path / "conversations.json"
    export_path.write_text(
        '[{"id":"c1","title":"t1","messages":[{"id":"m1","role":"user","text":"terraform ecs"}]}]',
        encoding="utf-8",
    )
    return load_export_artifact(export_path, max_bytes=1_000_000)


def test_prepare_chunks_rejects_unsupported_strategy(tmp_path: Path) -> None:
    settings = Settings()
    settings.ingest.chunking.strategy = "token"
    service = IngestService(settings=settings, embedder=StubEmbeddingProvider(), store=MemoryVectorStore())
    with pytest.raises(ValueError):
        service.prepare_chunks(_artifact(tmp_path))


def test_ingest_rejects_embedding_count_mismatch(tmp_path: Path) -> None:
    settings = Settings()
    service = IngestService(settings=settings, embedder=_BadEmbedder(), store=MemoryVectorStore())
    with pytest.raises(ValueError):
        service.ingest(_artifact(tmp_path))
