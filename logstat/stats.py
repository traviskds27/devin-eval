"""Aggregation helpers for JSON log records."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from typing import Any


def _duration(record: dict[str, Any]) -> float | None:
    value = record.get("duration_ms")
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def _percentile(values: list[float], fraction: float) -> float:
    """Linear-interpolation percentile over a sorted list of values."""
    if len(values) == 1:
        return values[0]
    position = fraction * (len(values) - 1)
    low = int(position)
    high = min(low + 1, len(values) - 1)
    return values[low] + (values[high] - values[low]) * (position - low)


def summarise(records: Iterable[dict[str, Any]], top: int = 3) -> dict[str, Any]:
    """Summarise log records.

    Returns the total number of records, a count per ``level`` value, duration
    statistics and the ``top`` slowest records ordered by ``duration_ms``
    descending. Records whose ``duration_ms`` is missing or not a number are
    excluded from the duration statistics but still counted in ``total``.
    """
    total = 0
    levels: Counter = Counter()
    timed = []
    for record in records:
        total += 1
        level = record.get("level")
        if level is not None:
            levels[str(level)] += 1
        if _duration(record) is not None:
            timed.append(record)

    timed.sort(key=lambda r: _duration(r) or 0.0, reverse=True)
    durations = sorted(_duration(r) or 0.0 for r in timed)

    return {
        "total": total,
        "levels": dict(levels),
        "slowest": timed[: max(top, 0)],
        "durations": {
            "count": len(durations),
            "min": durations[0] if durations else None,
            "max": durations[-1] if durations else None,
            "mean": sum(durations) / len(durations) if durations else None,
            "p50": _percentile(durations, 0.5) if durations else None,
            "p95": _percentile(durations, 0.95) if durations else None,
        },
    }
