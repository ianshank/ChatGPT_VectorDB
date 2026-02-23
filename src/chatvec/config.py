from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal, TypeVar


@dataclass
class PathsConfig:
    data_dir: str = ""
    artifacts_dir: str = ".chatvec_artifacts"
    store_dir: str = ".chatvec_store"


@dataclass
class ChunkingConfig:
    strategy: Literal["char", "token"] = "char"
    max_chars: int = 1800
    overlap: int = 200


@dataclass
class RedactionConfig:
    enabled: bool = True
    mode: Literal["safe", "aggressive"] = "safe"


@dataclass
class IdConfig:
    schema_version: str = "v1"


@dataclass
class IngestConfig:
    chunking: ChunkingConfig = field(default_factory=ChunkingConfig)
    redaction: RedactionConfig = field(default_factory=RedactionConfig)
    ids: IdConfig = field(default_factory=IdConfig)


@dataclass
class LocalSTConfig:
    model_name: str = "BAAI/bge-small-en-v1.5"


@dataclass
class EmbedConfig:
    provider: Literal["stub", "local_st"] = "stub"
    batch_size: int = 256
    normalize: bool = True
    local_st: LocalSTConfig = field(default_factory=LocalSTConfig)


@dataclass
class ChromaConfig:
    collection: str = "chat_history"
    telemetry: bool = False


@dataclass
class StoreConfig:
    backend: Literal["memory", "chroma"] = "memory"
    chroma: ChromaConfig = field(default_factory=ChromaConfig)


@dataclass
class QueryConfig:
    top_k_default: int = 8


@dataclass
class LoggingConfig:
    level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    json: bool = True


@dataclass
class LimitsConfig:
    max_export_bytes: int = 20_000_000


@dataclass
class AppConfig:
    name: str = "chatvec"
    env: Literal["dev", "test", "prod"] = "dev"
    debug: bool = False


@dataclass
class Settings:
    app: AppConfig = field(default_factory=AppConfig)
    paths: PathsConfig = field(default_factory=PathsConfig)
    ingest: IngestConfig = field(default_factory=IngestConfig)
    embed: EmbedConfig = field(default_factory=EmbedConfig)
    store: StoreConfig = field(default_factory=StoreConfig)
    query: QueryConfig = field(default_factory=QueryConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    limits: LimitsConfig = field(default_factory=LimitsConfig)

    @staticmethod
    def from_yaml(path: Path) -> Settings:
        raw = _load_yaml(path)
        settings = Settings()
        _merge_settings(settings, raw)
        _apply_env_overrides(settings)
        return settings


T = TypeVar("T")


def _assign_dataclass_fields(obj: Any, values: dict[str, Any]) -> None:
    for key, value in values.items():
        if not hasattr(obj, key):
            continue
        current = getattr(obj, key)
        if hasattr(current, "__dataclass_fields__") and isinstance(value, dict):
            _assign_dataclass_fields(current, value)
        else:
            setattr(obj, key, value)


def _merge_settings(settings: Settings, raw: dict[str, Any]) -> None:
    _assign_dataclass_fields(settings, raw)


def _coerce_value(value: str) -> Any:
    lowered = value.lower()
    if lowered in {"true", "false"}:
        return lowered == "true"
    try:
        return int(value)
    except ValueError:
        pass
    try:
        return float(value)
    except ValueError:
        pass
    return value


def _set_nested_attr(settings: Settings, parts: list[str], value: Any) -> None:
    node: Any = settings
    for part in parts[:-1]:
        if not hasattr(node, part):
            return
        node = getattr(node, part)
    if hasattr(node, parts[-1]):
        setattr(node, parts[-1], value)


def _apply_env_overrides(settings: Settings) -> None:
    prefix = "CHATVEC__"
    for key, value in os.environ.items():
        if not key.startswith(prefix):
            continue
        path_parts = key[len(prefix) :].lower().split("__")
        _set_nested_attr(settings, path_parts, _coerce_value(value))


def _load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")
    content = path.read_text(encoding="utf-8")
    try:
        import yaml

        loaded = yaml.safe_load(content)
        return loaded if isinstance(loaded, dict) else {}
    except ImportError:
        # Backward-compatible fallback parser: JSON is valid YAML subset.
        loaded = json.loads(content)
        return loaded if isinstance(loaded, dict) else {}


def resolve_settings(config_path: Path | None) -> Settings:
    settings = Settings()
    if config_path is not None:
        settings = Settings.from_yaml(config_path)
    else:
        _apply_env_overrides(settings)
    return settings
