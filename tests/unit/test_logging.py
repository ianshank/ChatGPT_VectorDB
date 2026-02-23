from __future__ import annotations

import json
import logging

from chatvec.logging import JsonFormatter, get_logger, new_run_id


def test_json_formatter_includes_run_id() -> None:
    record = logging.LogRecord("chatvec", logging.INFO, "", 1, "hello", (), None)
    record.__dict__["run_id"] = "rid-1"
    payload = json.loads(JsonFormatter().format(record))
    assert payload["run_id"] == "rid-1"
    assert payload["message"] == "hello"


def test_get_logger_adapter() -> None:
    logger = get_logger("chatvec.test", run_id=new_run_id())
    logger.info("ping")
    assert logger.extra is not None
    assert "run_id" in logger.extra
