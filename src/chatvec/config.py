from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class PathsConfig(BaseModel):
    data_dir: str = ""
    artifacts_dir: str = ".chatvec_artifacts"
    store_dir: str = ".chatvec_store"


class ChunkingConfig(BaseModel):
    strategy: Literal["char", "token"] = "char"
    max_chars: int = 1800
    overlap: int = 200


class RedactionConfig(BaseModel):
    enabled: bool = True
    mode: Literal["safe", "aggressive"] = "safe"


class IdConfig(BaseModel):
    schema_version: str = "v1"


class IngestConfig(BaseModel):
    chunking: ChunkingConfig = Field(default_factory=ChunkingConfig)
    redaction: RedactionConfig = Field(default_factory=RedactionConfig)
    ids: IdConfig = Field(default_factory=IdConfig)


class LocalSTConfig(BaseModel):
    model_name: str = "BAAI/bge-small-en-v1.5"


class EmbedConfig(BaseModel):
    provider: Literal["stub", "local_st"] = "stub"
    batch_size: int = 256
    normalize: bool = True
    local_st: LocalSTConfig = Field(default_factory=LocalSTConfig)


class ChromaConfig(BaseModel):
    collection: str = "chat_history"
    telemetry: bool = False


class StoreConfig(BaseModel):
    backend: Literal["memory", "chroma"] = "memory"
    chroma: ChromaConfig = Field(default_factory=ChromaConfig)


class QueryConfig(BaseModel):
    top_k_default: int = 8


class LoggingConfig(BaseModel):
    level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    json: bool = True


class LimitsConfig(BaseModel):
    max_export_bytes: int = 20_000_000


class AppConfig(BaseModel):
    name: str = "chatvec"
    env: Literal["dev", "test", "prod"] = "dev"
    debug: bool = False


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="CHATVEC__", env_nested_delimiter="__")

    app: AppConfig = Field(default_factory=AppConfig)
    paths: PathsConfig = Field(default_factory=PathsConfig)
    ingest: IngestConfig = Field(default_factory=IngestConfig)
    embed: EmbedConfig = Field(default_factory=EmbedConfig)
    store: StoreConfig = Field(default_factory=StoreConfig)
    query: QueryConfig = Field(default_factory=QueryConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    limits: LimitsConfig = Field(default_factory=LimitsConfig)

    @staticmethod
    def from_yaml(path: Path) -> Settings:
        try:
            import yaml
        except ImportError as exc:
            raise RuntimeError("PyYAML is required to load YAML config files") from exc
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        return Settings.model_validate(raw)


def resolve_settings(config_path: Path | None) -> Settings:
    if config_path is None:
        return Settings()
    return Settings.from_yaml(config_path)
