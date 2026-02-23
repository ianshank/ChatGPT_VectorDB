from __future__ import annotations

import json
import logging
import sys
import uuid
from typing import Any


def new_run_id() -> str:
    return str(uuid.uuid4())


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        run_id = getattr(record, "run_id", None)
        if run_id:
            payload["run_id"] = run_id
        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


def setup_logging(level: str, use_json: bool) -> None:
    logger = logging.getLogger("chatvec")
    logger.handlers.clear()
    logger.setLevel(getattr(logging, level))
    logger.propagate = False

    handler = logging.StreamHandler(sys.stdout)
    if use_json:
        handler.setFormatter(JsonFormatter())
    else:
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
    logger.addHandler(handler)


def get_logger(name: str, run_id: str | None = None) -> logging.LoggerAdapter[logging.Logger]:
    base_name = name if name.startswith("chatvec") else f"chatvec.{name}"
    return logging.LoggerAdapter(logging.getLogger(base_name), {"run_id": run_id} if run_id else {})
