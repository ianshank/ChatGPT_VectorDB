from __future__ import annotations

from pathlib import Path

from chatvec.config import Settings
from chatvec.embed.stub import StubEmbeddingProvider
from chatvec.ingest.service import IngestService
from chatvec.query.service import QueryService
from chatvec.store.memory_store import MemoryVectorStore
from chatvec.utils.io import load_export_artifact


def test_ingest_and_query_memory(tmp_path: Path) -> None:
    export_path = tmp_path / "conversations.json"
    export_path.write_text(
        '[{"id":"c1","title":"t1","messages":[{"id":"m1","role":"user","text":"terraform ecs"}]}]',
        encoding="utf-8",
    )
    artifact = load_export_artifact(export_path, max_bytes=1_000_000)
    store = MemoryVectorStore()
    embedder = StubEmbeddingProvider()
    ingest = IngestService(settings=Settings(), embedder=embedder, store=store)
    summary = ingest.ingest(artifact)
    assert summary["chunks"] >= 1

    query = QueryService(embedder=embedder, store=store, top_k_default=3)
    result = query.query("terraform", top_k=1)
    docs = result.get("documents")
    assert isinstance(docs, list)
    assert docs
