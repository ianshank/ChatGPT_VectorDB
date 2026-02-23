from __future__ import annotations

from datetime import datetime, timezone

from chatvec.domain.models import Message, Provenance


class ChatGPTLinearParser:
    format_name = "chatgpt_linear_v1"
    schema_version = "v1"

    def parse(self, payload: dict[str, object] | list[object]) -> list[Message]:
        conversations = payload if isinstance(payload, list) else payload.get("conversations", [])
        if not isinstance(conversations, list):
            return []
        results: list[Message] = []
        for convo in conversations:
            if not isinstance(convo, dict):
                continue
            convo_id = str(convo.get("id") or convo.get("conversation_id") or "")
            title = str(convo.get("title") or "(untitled)")
            messages = convo.get("messages", [])
            if not isinstance(messages, list):
                continue
            for msg in messages:
                if not isinstance(msg, dict):
                    continue
                role = msg.get("role")
                if role not in {"user", "assistant", "system"}:
                    continue
                text = str(msg.get("text") or "").strip()
                if not text:
                    continue
                msg_id = str(msg.get("id") or "")
                t = _iso(msg.get("create_time"))
                prov = Provenance(
                    source="chat_export",
                    conversation_id=convo_id,
                    conversation_title=title,
                    message_id=msg_id,
                    role=role,
                    message_time_iso=t,
                )
                results.append(Message(provenance=prov, text=text))
        return results


def _iso(value: object) -> str | None:
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value, tz=timezone.utc).isoformat()
    return None
