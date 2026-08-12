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
    assert summary["total"] == 0
    assert summary["levels"] == {}
    assert summary["slowest"] == []
    assert summary["durations"] == {
        "count": 0,
        "min": None,
        "max": None,
        "mean": None,
        "p50": None,
        "p95": None,
    }


def test_summarise_ignores_missing_fields():
    summary = summarise([{"message": "no level or duration"}], top=3)
    assert summary["total"] == 1
    assert summary["levels"] == {}
    assert summary["slowest"] == []
    assert summary["durations"]["count"] == 0


def test_summarise_ignores_non_numeric_and_boolean_durations():
    records = [
        {"duration_ms": True},
        {"duration_ms": "120"},
        {"duration_ms": None},
        {"duration_ms": 5},
    ]
    summary = summarise(records, top=5)
    assert summary["total"] == 4
    assert summary["durations"]["count"] == 1
    assert [r["duration_ms"] for r in summary["slowest"]] == [5]


def test_summarise_duration_statistics():
    records = [{"duration_ms": value} for value in (10, 20, 30, 40)]
    durations = summarise(records)["durations"]
    assert durations["min"] == 10
    assert durations["max"] == 40
    assert durations["mean"] == 25
    assert durations["p50"] == 25
    assert durations["p95"] == 38.5


def test_summarise_accepts_iterator_and_zero_top():
    summary = summarise(iter([{"level": "INFO", "duration_ms": 1}]), top=0)
    assert summary["total"] == 1
    assert summary["slowest"] == []
