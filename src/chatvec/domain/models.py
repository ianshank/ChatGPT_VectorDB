from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Role = Literal["user", "assistant", "system"]


@dataclass(frozen=True)
class Provenance:
    source: str
    conversation_id: str
    conversation_title: str
    message_id: str
    role: Role
    message_time_iso: str | None


@dataclass(frozen=True)
class Message:
    provenance: Provenance
    text: str


@dataclass(frozen=True)
class Document:
    provenance: Provenance
    text: str


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    provenance: Provenance
    chunk_index: int
    text: str
    metadata: dict[str, object]
