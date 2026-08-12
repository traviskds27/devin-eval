from logstat.stats import summarise


def test_summarise_counts_levels_and_slowest():
    records = [
        {"level": "INFO", "duration_ms": 10, "message": "a"},
        {"level": "ERROR", "duration_ms": 90, "message": "b"},
        {"level": "INFO", "duration_ms": 50, "message": "c"},
    ]
    summary = summarise(records, top=2)
    assert summary["total"] == 3
    assert summary["levels"] == {"INFO": 2, "ERROR": 1}
    assert [r["message"] for r in summary["slowest"]] == ["b", "c"]


def test_summarise_empty():
    summary = summarise([], top=3)
    assert summary == {"total": 0, "levels": {}, "slowest": []}


def test_summarise_ignores_missing_fields():
    summary = summarise([{"message": "no level or duration"}], top=3)
    assert summary["total"] == 1
    assert summary["levels"] == {}
    assert summary["slowest"] == []
