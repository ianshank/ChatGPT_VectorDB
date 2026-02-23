from __future__ import annotations

from chatvec import cli


def test_cli_module_imports_without_optional_deps() -> None:
    assert hasattr(cli, "app")
    assert cli._settings().query.top_k_default > 0
