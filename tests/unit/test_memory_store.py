import pytest

from chatvec.store.memory_store import MemoryVectorStore


def test_query_raises_for_dimension_mismatch() -> None:
    store = MemoryVectorStore()
    store.upsert(ids=["a"], vectors=[[1.0, 0.0]], metadatas=[{}], documents=["doc"])
    with pytest.raises(ValueError):
        store.query([1.0], top_k=1)
