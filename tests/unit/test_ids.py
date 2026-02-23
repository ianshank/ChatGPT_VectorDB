from chatvec.domain.ids import make_chunk_id
from chatvec.domain.models import Provenance


def test_make_chunk_id_deterministic() -> None:
    prov = Provenance("chat_export", "c1", "t", "m1", "user", "2026-01-01T00:00:00")
    assert make_chunk_id(schema_version="v1", provenance=prov, chunk_index=0) == make_chunk_id(
        schema_version="v1", provenance=prov, chunk_index=0
    )


def test_make_chunk_id_schema_changes() -> None:
    prov = Provenance("chat_export", "c1", "t", "m1", "user", None)
    assert make_chunk_id(schema_version="v1", provenance=prov, chunk_index=0) != make_chunk_id(
        schema_version="v2", provenance=prov, chunk_index=0
    )
