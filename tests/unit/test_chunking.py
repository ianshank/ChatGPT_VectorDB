from chatvec.ingest.chunking import chunk_text


def test_chunking_overlap() -> None:
    text = "a" * 20
    chunks = chunk_text(text, max_chars=10, overlap=2)
    assert len(chunks) == 3
    assert chunks[0] == "a" * 10
