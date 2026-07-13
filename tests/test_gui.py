from gui.app import parse_margin_values, supports_drag_and_drop


class DummyWidget:
    pass


def test_supports_drag_and_drop_returns_false_when_api_is_missing() -> None:
    assert supports_drag_and_drop(DummyWidget()) is False


def test_parse_margin_values_uses_mm_defaults() -> None:
    values = {"top": "12", "right": "10", "bottom": "8", "left": "6"}
    assert parse_margin_values(values) == (6.0, 8.0, 10.0, 12.0)
