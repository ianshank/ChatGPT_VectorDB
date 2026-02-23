from __future__ import annotations

import hashlib
import json
from dataclasses import asdict
from typing import Any

from chatvec.domain.models import Provenance


def stable_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def make_chunk_id(*, schema_version: str, provenance: Provenance, chunk_index: int) -> str:
    payload = {
        "schema_version": schema_version,
        "provenance": asdict(provenance),
        "chunk_index": chunk_index,
    }
    return hashlib.sha256(stable_json(payload).encode("utf-8")).hexdigest()
