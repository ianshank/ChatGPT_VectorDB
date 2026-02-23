# chatvec

Config-driven template and implementation for ingesting chat exports into a vector store.

## Features
- Backward-compatible parser detection for mapping/tree and linear exports.
- Deterministic chunk IDs for idempotent ingest.
- Pluggable embedding providers (`stub`, `local_st`).
- Pluggable stores (`memory`, `chroma`).
- Structured logging with ingestion correlation IDs.
- CLI commands: `validate-export`, `ingest`, `query`, `stats`.

## Quickstart
```bash
pip install -e ".[dev]"
chatvec --config config/default.yaml validate-export --path /path/to/conversations.json
```

## Verification
```bash
ruff check .
mypy .
pytest -q
```
