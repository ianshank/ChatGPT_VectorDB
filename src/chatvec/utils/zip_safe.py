from __future__ import annotations

import zipfile
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import PurePosixPath

from chatvec.domain.errors import ExportLoadError, SecurityError


@dataclass(frozen=True)
class ZipMember:
    name: str
    size: int


def _is_safe_member_name(name: str) -> bool:
    member = PurePosixPath(name)
    if member.is_absolute():
        return False
    return not any(part == ".." for part in member.parts)


def list_members(zip_path: str) -> list[ZipMember]:
    try:
        with zipfile.ZipFile(zip_path, "r") as zf:
            members: list[ZipMember] = []
            for info in zf.infolist():
                if not _is_safe_member_name(info.filename):
                    raise SecurityError(f"Unsafe zip member path: {info.filename}")
                members.append(ZipMember(name=info.filename, size=info.file_size))
            return members
    except (zipfile.BadZipFile, OSError) as exc:
        raise ExportLoadError(f"Failed to read zip: {exc}") from exc


def choose_preferred_member(
    members: Iterable[ZipMember], *, preferred_names: list[str], fallback_suffixes: list[str]
) -> str | None:
    names = [member.name for member in members]
    for preferred in preferred_names:
        if preferred in names:
            return preferred
    for suffix in fallback_suffixes:
        for name in names:
            if name.endswith(suffix):
                return name
    return None


def read_member_bytes(zip_path: str, member_name: str, *, max_bytes: int) -> bytes:
    if max_bytes <= 0:
        raise ValueError("max_bytes must be > 0")
    if not _is_safe_member_name(member_name):
        raise SecurityError(f"Unsafe zip member path: {member_name}")
    try:
        with zipfile.ZipFile(zip_path, "r") as zf:
            info = zf.getinfo(member_name)
            if info.file_size > max_bytes:
                raise ExportLoadError(f"Zip member too large: {member_name}")
            with zf.open(info, "r") as handle:
                payload = handle.read(max_bytes + 1)
                if len(payload) > max_bytes:
                    raise ExportLoadError(f"Zip member exceeds max bytes: {member_name}")
                return payload
    except KeyError as exc:
        raise ExportLoadError(f"Zip member not found: {member_name}") from exc
    except (zipfile.BadZipFile, OSError) as exc:
        raise ExportLoadError(f"Failed to read zip member: {exc}") from exc
