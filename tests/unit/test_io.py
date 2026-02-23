from pathlib import Path

from chatvec.utils.io import load_export_artifact


def test_load_json_export(tmp_path: Path) -> None:
    p = tmp_path / "conversations.json"
    p.write_text("[]", encoding="utf-8")
    artifact = load_export_artifact(p, max_bytes=100)
    assert artifact.source_type == "json"
    assert artifact.payload == []
