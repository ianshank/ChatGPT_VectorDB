from __future__ import annotations

from typing import Any

from chatvec.domain.models import Chunk
from chatvec.embed.base import EmbeddingProvider
from chatvec.ingest.build_docs import build_chunks, build_documents
from chatvec.ingest.detector import ExportDetector
from chatvec.store.base import VectorStore
from chatvec.utils.io import ExportArtifact
from chatvec.utils.redact import redact


class IngestService:
    def __init__(self, *, settings: Any, embedder: EmbeddingProvider, store: VectorStore) -> None:
        self._settings = settings
        self._embedder = embedder
        self._store = store
        self._detector = ExportDetector()

    def ingest(self, artifact: ExportArtifact) -> dict[str, int]:
        parser = self._detector.select_parser(artifact.payload)
        messages = parser.parse(artifact.payload)
        redacted_messages = []
        for message in messages:
            result = redact(
                message.text,
                enabled=self._settings.ingest.redaction.enabled,
                mode=self._settings.ingest.redaction.mode,
            )
            redacted_messages.append(type(message)(provenance=message.provenance, text=result.text))
        documents = build_documents(redacted_messages)
        chunks = build_chunks(
            documents,
            max_chars=self._settings.ingest.chunking.max_chars,
            overlap=self._settings.ingest.chunking.overlap,
            schema_version=self._settings.ingest.ids.schema_version,
        )
        self._upsert_chunks(chunks)
        return {"messages": len(messages), "chunks": len(chunks)}

    def _upsert_chunks(self, chunks: list[Chunk]) -> None:
        batch_size = self._settings.embed.batch_size
        for start in range(0, len(chunks), batch_size):
            batch = chunks[start : start + batch_size]
            documents = [chunk.text for chunk in batch]
            vectors = self._embedder.embed_texts(documents)
            self._store.upsert(
                ids=[chunk.chunk_id for chunk in batch],
                vectors=vectors,
                metadatas=[chunk.metadata for chunk in batch],
                documents=documents,
            )
