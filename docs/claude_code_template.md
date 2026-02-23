# Claude Code Prompt Template (Chatvec)

## Objective
Build a local-first, pluggable chat export ingestion + retrieval system with strict lint/type/test gates.

## Constraints
- Python 3.11+
- No hard-coded secrets/paths
- Config + env-driven behavior
- Backward-compatible export parsing

## Verification Loop
1. `ruff check .`
2. `mypy .`
3. `pytest -q`

## Required CLI Commands
- `validate-export`
- `ingest`
- `query`
- `stats`

## C4 Architecture
Reference: `docs/c4.md`.

## Extension Points
- Add parser via `ingest/parsers/`
- Add embedding provider via `embed/`
- Add vector store adapter via `store/`
