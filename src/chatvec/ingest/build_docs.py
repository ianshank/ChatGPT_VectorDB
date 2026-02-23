from __future__ import annotations

from chatvec.domain.ids import make_chunk_id
from chatvec.domain.models import Chunk, Document, Message
from chatvec.ingest.chunking import chunk_text


def build_documents(messages: list[Message]) -> list[Document]:
    return [Document(provenance=m.provenance, text=f"[{m.provenance.role}]\n{m.text}".strip()) for m in messages]


def build_chunks(
    documents: list[Document], *, max_chars: int, overlap: int, schema_version: str
) -> list[Chunk]:
    chunks: list[Chunk] = []
    for doc in documents:
        for idx, text in enumerate(chunk_text(doc.text, max_chars=max_chars, overlap=overlap)):
            chunk_id = make_chunk_id(
                schema_version=schema_version,
                provenance=doc.provenance,
                chunk_index=idx,
            )
            metadata: dict[str, object] = {
                "conversation_id": doc.provenance.conversation_id,
                "title": doc.provenance.conversation_title,
                "role": doc.provenance.role,
                "message_id": doc.provenance.message_id,
                "message_create_time": doc.provenance.message_time_iso,
                "chunk_index": idx,
            }
            chunks.append(
                Chunk(
                    chunk_id=chunk_id,
                    provenance=doc.provenance,
                    chunk_index=idx,
                    text=text,
                    metadata=metadata,
                )
            )
    return chunks
