from __future__ import annotations

from chatvec.domain.errors import ExportFormatError
from chatvec.ingest.parsers.base import ExportParser
from chatvec.ingest.parsers.chatgpt_linear_v1 import ChatGPTLinearParser
from chatvec.ingest.parsers.chatgpt_tree_v1 import ChatGPTTreeParser


class ExportDetector:
    def __init__(self) -> None:
        self._tree = ChatGPTTreeParser()
        self._linear = ChatGPTLinearParser()

    def select_parser(self, payload: dict[str, object] | list[object]) -> ExportParser:
        first = _first_conversation(payload)
        if not isinstance(first, dict):
            raise ExportFormatError("No conversation objects found")
        if isinstance(first.get("mapping"), dict):
            return self._tree
        if isinstance(first.get("messages"), list):
            return self._linear
        raise ExportFormatError("Unsupported export format")


def _first_conversation(payload: dict[str, object] | list[object]) -> object:
    conversations = payload if isinstance(payload, list) else payload.get("conversations")
    if isinstance(conversations, list) and conversations:
        return conversations[0]
    return None
