from slot_pulse.api.client import parse_hit


def test_parse_iso_date() -> None:
    hit = parse_hit("alpha", "Alpha Center", {"date": "2026-12-10", "available": True})
    assert hit is not None
    assert hit.slot_date == "2026-12-10"
    assert hit.site_label == "Alpha Center"


def test_parse_empty() -> None:
    assert parse_hit("alpha", "Alpha", {}) is None
