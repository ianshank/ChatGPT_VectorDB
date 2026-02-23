from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

try:
    import typer
except ImportError:  # pragma: no cover
    class _FallbackTyper:
        def __init__(self, *_args: Any, **_kwargs: Any) -> None:
            pass

        def command(self, *_args: Any, **_kwargs: Any) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
            def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
                return func

            return decorator

        callback = command

    class _FallbackModule:
        Typer = _FallbackTyper

        @staticmethod
        def Option(default: Any, *_args: Any, **_kwargs: Any) -> Any:
            return default

    typer = _FallbackModule()

try:
    from rich import print as rich_print
except ImportError:  # pragma: no cover
    rich_print = print

from chatvec.config import Settings, resolve_settings
from chatvec.embed.factory import make_embedder
from chatvec.exporter.jsonl import export_instruction_jsonl
from chatvec.ingest.build_docs import build_chunks, build_documents
from chatvec.ingest.detector import ExportDetector
from chatvec.ingest.service import IngestService
from chatvec.logging import get_logger, new_run_id, setup_logging
from chatvec.query.service import QueryService
from chatvec.store.factory import make_store
from chatvec.utils.io import load_export_artifact

app = typer.Typer(add_completion=False, help="Chat export -> embed -> vector DB pipeline")
_STATE: dict[str, Settings] = {}


@app.callback()
def main(
    config: Path | None = typer.Option(None, "--config", "-c", exists=True, dir_okay=False),
) -> None:
    settings = resolve_settings(config)
    setup_logging(settings.logging.level, settings.logging.json)
    _STATE["settings"] = settings


def _settings() -> Settings:
    return _STATE.get("settings", Settings())


@app.command("validate-export")
def validate_export(path: Path = typer.Option(..., "--path", "-p", exists=True)) -> None:
    rid = new_run_id()
    log = get_logger("chatvec.validate", run_id=rid)
    settings = _settings()
    artifact = load_export_artifact(path, max_bytes=settings.limits.max_export_bytes)
    log.info("validate_export.success", extra={"run_id": rid})
    rich_print(f"[green]OK[/green] source={artifact.source_type} member={artifact.selected_member}")


@app.command()
def ingest(path: Path = typer.Option(..., "--path", "-p", exists=True)) -> None:
    rid = new_run_id()
    settings = _settings()
    log = get_logger("chatvec.ingest", run_id=rid)
    artifact = load_export_artifact(path, max_bytes=settings.limits.max_export_bytes)
    embedder = make_embedder(settings.embed)
    store = make_store(settings)
    service = IngestService(settings=settings, embedder=embedder, store=store)
    stats = service.ingest(artifact)
    log.info("ingest.completed")
    rich_print(f"[green]Ingested[/green] messages={stats['messages']} chunks={stats['chunks']}")


@app.command()
def query(text: str = typer.Option(..., "--text", "-t"), top_k: int = typer.Option(0, "--top-k")) -> None:
    settings = _settings()
    embedder = make_embedder(settings.embed)
    store = make_store(settings)
    svc = QueryService(embedder=embedder, store=store, top_k_default=settings.query.top_k_default)
    result = svc.query(text, top_k=top_k if top_k > 0 else None)
    rich_print(result)


@app.command("export-jsonl")
def export_jsonl(
    path: Path = typer.Option(..., "--path", "-p", exists=True),
    output: Path = typer.Option(..., "--output", "-o"),
) -> None:
    settings = _settings()
    artifact = load_export_artifact(path, max_bytes=settings.limits.max_export_bytes)
    parser = ExportDetector().select_parser(artifact.payload)
    messages = parser.parse(artifact.payload)
    chunks = build_chunks(
        build_documents(messages),
        max_chars=settings.ingest.chunking.max_chars,
        overlap=settings.ingest.chunking.overlap,
        schema_version=settings.ingest.ids.schema_version,
    )
    count = export_instruction_jsonl(chunks, output)
    rich_print(f"[green]Exported[/green] rows={count} -> {output}")


@app.command()
def stats() -> None:
    settings = _settings()
    store = make_store(settings)
    rich_print(store.stats())


if __name__ == "__main__":  # pragma: no cover
    app()
