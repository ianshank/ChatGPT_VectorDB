## Build Commands
- `pip install -e ".[dev]"`: install project with developer tooling.
- `ruff check .`: linting.
- `mypy .`: static typing checks.

## Test Commands
- `pytest -q`: run full test suite.

## Architecture Decisions
- 2026-02-23: Parser adapters selected by `ExportDetector` for export format drift.
- 2026-02-23: Chunk IDs are deterministic SHA256 over provenance + schema version + chunk index.

## Known Issues
- `memory` backend is process-local and non-persistent.
- `local_st` and `chroma` require optional dependencies.
