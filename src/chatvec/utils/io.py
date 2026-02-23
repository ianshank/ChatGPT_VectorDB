from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from chatvec.domain.errors import ExportLoadError
from chatvec.utils.zip_safe import choose_preferred_member, list_members, read_member_bytes


@dataclass(frozen=True)
class ExportArtifact:
    payload: Any
    source_path: str
    source_type: str
    selected_member: str | None


def load_export_artifact(
    path: Path,
    *,
    max_bytes: int,
    preferred_names: list[str] | None = None,
    fallback_suffixes: list[str] | None = None,
) -> ExportArtifact:
    if max_bytes <= 0:
        raise ValueError("max_bytes must be > 0")
    preferred = preferred_names or ["conversations.json", "data/conversations.json"]
    suffixes = fallback_suffixes or [".json"]

    if not path.exists():
        raise ExportLoadError(f"Path does not exist: {path}")
    if path.suffix.lower() == ".json":
        raw = path.read_bytes()
        if len(raw) > max_bytes:
            raise ExportLoadError("JSON file too large")
        return ExportArtifact(_parse_json(raw, str(path)), str(path), "json", None)
    if path.suffix.lower() == ".zip":
        members = list_members(str(path))
        member = choose_preferred_member(members, preferred_names=preferred, fallback_suffixes=suffixes)
        if member is None:
            raise ExportLoadError("No JSON member found in zip")
        raw = read_member_bytes(str(path), member, max_bytes=max_bytes)
        return ExportArtifact(_parse_json(raw, f"{path}::{member}"), str(path), "zip", member)
    raise ExportLoadError("Unsupported file type")


def _parse_json(data: bytes, context: str) -> Any:
    try:
        return json.loads(data.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ExportLoadError(f"Invalid JSON for {context}") from exc
