from __future__ import annotations

from pathlib import Path

from _pytest.monkeypatch import MonkeyPatch

from chatvec.config import Settings, resolve_settings


def test_resolve_settings_from_json_subset_yaml(tmp_path: Path) -> None:
    config_file = tmp_path / "config.yaml"
    config_file.write_text('{"store": {"backend": "memory"}, "query": {"top_k_default": 3}}')
    settings = resolve_settings(config_file)
    assert isinstance(settings, Settings)
    assert settings.store.backend == "memory"
    assert settings.query.top_k_default == 3


def test_env_override_applied(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setenv("CHATVEC__QUERY__TOP_K_DEFAULT", "12")
    settings = resolve_settings(None)
    assert settings.query.top_k_default == 12
