from chatvec.utils.redact import redact


def test_redact_safe() -> None:
    output = redact("api_key=secret-value", enabled=True, mode="safe")
    assert output.redacted
    assert "REDACTED" in output.text
