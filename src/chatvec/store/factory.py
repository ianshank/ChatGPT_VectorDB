from __future__ import annotations

from pathlib import Path

from chatvec.config import Settings
from chatvec.store.base import VectorStore
from chatvec.store.chroma_store import ChromaVectorStore
from chatvec.store.memory_store import MemoryVectorStore


def make_store(settings: Settings) -> VectorStore:
    if settings.store.backend == "memory":
        return MemoryVectorStore()
    if settings.store.backend == "chroma":
        persist_dir = Path(settings.paths.store_dir)
        return ChromaVectorStore(
            persist_dir=persist_dir,
            collection_name=settings.store.chroma.collection,
            telemetry=settings.store.chroma.telemetry,
        )
    raise ValueError(f"Unsupported store backend: {settings.store.backend}")
