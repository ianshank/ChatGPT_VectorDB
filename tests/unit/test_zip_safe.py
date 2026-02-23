import zipfile
from pathlib import Path

import pytest

from chatvec.domain.errors import SecurityError
from chatvec.utils.zip_safe import list_members


def _build_zip(path: Path, members: dict[str, bytes]) -> Path:
    target = path / "data.zip"
    with zipfile.ZipFile(target, "w") as zf:
        for name, payload in members.items():
            zf.writestr(name, payload)
    return target


def test_rejects_unsafe_member(tmp_path: Path) -> None:
    zpath = _build_zip(tmp_path, {"../evil.json": b"{}"})
    with pytest.raises(SecurityError):
        list_members(str(zpath))
