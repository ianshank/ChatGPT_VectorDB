from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from chatvec.domain.models import Message, Provenance


class ChatGPTTreeParser:
    format_name = "chatgpt_tree_v1"
    schema_version = "v1"

    def parse(self, payload: dict[str, object] | list[object]) -> list[Message]:
        conversations = payload if isinstance(payload, list) else payload.get("conversations", [])
        if not isinstance(conversations, list):
            return []

        messages: list[Message] = []
        for convo in conversations:
            if not isinstance(convo, dict):
                continue
            convo_id = str(convo.get("id") or convo.get("conversation_id") or "")
            title = str(convo.get("title") or "(untitled)")
            mapping = convo.get("mapping")
            if not isinstance(mapping, dict):
                continue

            rows: list[tuple[float | None, Message]] = []
            for node_id, node in mapping.items():
                if not isinstance(node, dict):
                    continue
                msg = node.get("message")
                if not isinstance(msg, dict):
                    continue
                author = msg.get("author")
                if not isinstance(author, dict):
                    continue
                role = author.get("role")
                if role not in {"user", "assistant", "system"}:
                    continue
                text = _extract_message_text(msg)
                if not text:
                    continue
                create_raw = msg.get("create_time")
                create_time = create_raw if isinstance(create_raw, (int, float)) else None
                rows.append(
                    (
                        create_time,
                        Message(
                            provenance=Provenance(
                                source="chat_export",
                                conversation_id=convo_id,
                                conversation_title=title,
                                message_id=str(node_id),
                                role=role,
                                message_time_iso=_iso(create_time),
                            ),
                            text=text,
                        ),
                    )
                )
            rows.sort(key=lambda item: (item[0] is None, item[0] or 0))
            messages.extend(message for _, message in rows)
        return messages


def _extract_message_text(message: dict[str, Any]) -> str:
    content = message.get("content")
    if not isinstance(content, dict):
        return ""
    parts = content.get("parts")
    if isinstance(parts, list):
        return "\n".join(str(item) for item in parts if item is not None).strip()
    text = content.get("text")
    if text is None:
        return ""
    return str(text).strip()


def _iso(value: float | None) -> str | None:
    if value is None:
        return None
    return datetime.fromtimestamp(value, tz=timezone.utc).isoformat()
