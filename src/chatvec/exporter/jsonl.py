from __future__ import annotations

import json
from pathlib import Path

from chatvec.domain.models import Chunk


def export_instruction_jsonl(chunks: list[Chunk], output_path: Path) -> int:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with output_path.open("w", encoding="utf-8") as handle:
        for chunk in chunks:
            row = {
                "instruction": f"Summarize conversation context for {chunk.provenance.conversation_title}",
                "input": chunk.text,
                "output": "",
                "metadata": chunk.metadata,
            }
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
            count += 1
    return count
