from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

Mode = Literal["safe", "aggressive"]


@dataclass(frozen=True)
class RedactionResult:
    text: str
    redacted: bool


_SAFE_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"), "sk-***REDACTED***"),
    (re.compile(r"(?i)\b(api[_-]?key)\b\s*[:=]\s*([^\s\"']+)"), r"\1=***REDACTED***"),
]
_AGGRESSIVE_PATTERNS: list[tuple[re.Pattern[str], str]] = [*_SAFE_PATTERNS,
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "AKIA***REDACTED***"),
    (re.compile(r"(?i)\b(password|passwd|pwd)\b\s*[:=]\s*([^\s\"']+)"), r"\1=***REDACTED***"),
]


def redact(text: str, *, enabled: bool, mode: Mode) -> RedactionResult:
    if not enabled:
        return RedactionResult(text=text, redacted=False)

    patterns = _SAFE_PATTERNS if mode == "safe" else _AGGRESSIVE_PATTERNS
    out = text
    changed = False
    for pat, repl in patterns:
        updated = pat.sub(repl, out)
        if updated != out:
            changed = True
            out = updated
    return RedactionResult(text=out, redacted=changed)
