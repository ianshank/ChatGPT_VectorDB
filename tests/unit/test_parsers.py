from chatvec.ingest.parsers.chatgpt_tree_v1 import ChatGPTTreeParser


def test_tree_parser_extracts_parts() -> None:
    payload: list[object] = [
        {
            "id": "cid",
            "title": "title",
            "mapping": {
                "n1": {
                    "message": {
                        "author": {"role": "user"},
                        "content": {"parts": ["hello"]},
                        "create_time": 1,
                    }
                }
            },
        }
    ]
    messages = ChatGPTTreeParser().parse(payload)
    assert len(messages) == 1
    assert messages[0].text == "hello"
