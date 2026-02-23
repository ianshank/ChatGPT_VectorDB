from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from chatvec.embed.stub import StubEmbeddingProvider
from chatvec.ingest.service import IngestService
from chatvec.query.service import QueryService
from chatvec.store.memory_store import MemoryVectorStore
from chatvec.utils.io import load_export_artifact


@dataclass
class _Redaction:
    enabled: bool = True
    mode: str = "safe"


@dataclass
class _Chunking:
    max_chars: int = 100
    overlap: int = 10


@dataclass
class _Ids:
    schema_version: str = "v1"


@dataclass
class _Ingest:
    redaction: _Redaction = field(default_factory=_Redaction)
    chunking: _Chunking = field(default_factory=_Chunking)
    ids: _Ids = field(default_factory=_Ids)


@dataclass
class _Embed:
    batch_size: int = 10


@dataclass
class _Settings:
    ingest: _Ingest = field(default_factory=_Ingest)
    embed: _Embed = field(default_factory=_Embed)


def test_ingest_and_query_memory(tmp_path: Path) -> None:
    export_path = tmp_path / "conversations.json"
    export_path.write_text(
        '[{"id":"c1","title":"t1","messages":[{"id":"m1","role":"user","text":"terraform ecs"}]}]',
        encoding="utf-8",
    )
    artifact = load_export_artifact(export_path, max_bytes=1_000_000)
    store = MemoryVectorStore()
    embedder = StubEmbeddingProvider()
    ingest = IngestService(settings=_Settings(), embedder=embedder, store=store)
    summary = ingest.ingest(artifact)
    assert summary["chunks"] >= 1

    query = QueryService(embedder=embedder, store=store, top_k_default=3)
    result = query.query("terraform", top_k=1)
    docs = result.get("documents")
    assert isinstance(docs, list)
    assert docs
