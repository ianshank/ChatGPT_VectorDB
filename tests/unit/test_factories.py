from __future__ import annotations

from dataclasses import dataclass, field

import pytest

from chatvec.embed.factory import make_embedder
from chatvec.store.factory import make_store


@dataclass
class _LocalST:
    model_name: str = "m"


@dataclass
class _Embed:
    provider: str = "stub"
    normalize: bool = True
    local_st: _LocalST = field(default_factory=_LocalST)


@dataclass
class _Chroma:
    collection: str = "c"
    telemetry: bool = False


@dataclass
class _Store:
    backend: str = "memory"
    chroma: _Chroma = field(default_factory=_Chroma)


@dataclass
class _Paths:
    store_dir: str = ".tmp"


@dataclass
class _Settings:
    store: _Store = field(default_factory=_Store)
    paths: _Paths = field(default_factory=_Paths)


def test_make_embedder_stub() -> None:
    embedder = make_embedder(_Embed())
    vectors = embedder.embed_texts(["hello"])
    assert len(vectors) == 1


def test_make_embedder_invalid_provider() -> None:
    with pytest.raises(ValueError):
        make_embedder(_Embed(provider="unknown"))


def test_make_store_memory() -> None:
    store = make_store(_Settings())
    assert store.stats()["backend"] == "memory"


def test_make_store_invalid_backend() -> None:
    settings = _Settings(store=_Store(backend="unknown"))
    with pytest.raises(ValueError):
        make_store(settings)
