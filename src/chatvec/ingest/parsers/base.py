from __future__ import annotations

from typing import Protocol

from chatvec.domain.models import Message


class ExportParser(Protocol):
    format_name: str
    schema_version: str

    def parse(self, payload: dict[str, object] | list[object]) -> list[Message]:
        """Parse raw payload into normalized messages."""
