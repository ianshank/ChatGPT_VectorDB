from chatvec.ingest.detector import ExportDetector


def test_detector_tree() -> None:
    payload: list[object] = [{"mapping": {}}]
    parser = ExportDetector().select_parser(payload)
    assert parser.format_name == "chatgpt_tree_v1"


def test_detector_linear() -> None:
    payload: list[object] = [{"messages": []}]
    parser = ExportDetector().select_parser(payload)
    assert parser.format_name == "chatgpt_linear_v1"
