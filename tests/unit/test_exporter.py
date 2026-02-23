from __future__ import annotations

import json
from pathlib import Path

from chatvec.domain.models import Chunk, Provenance
from chatvec.exporter.jsonl import export_instruction_jsonl


def test_export_instruction_jsonl(tmp_path: Path) -> None:
    out = tmp_path / "out.jsonl"
    prov = Provenance("src", "c1", "t", "m1", "user", None)
    chunk = Chunk("id1", prov, 0, "hello", {"conversation_id": "c1"})
    count = export_instruction_jsonl([chunk], out)
    assert count == 1
    data = json.loads(out.read_text().strip())
    assert data["input"] == "hello"
