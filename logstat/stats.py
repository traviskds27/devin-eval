"""Aggregation helpers for JSON log records."""

from collections import Counter
from typing import Any, Dict, Iterable, List


def summarise(records: Iterable[Dict[str, Any]], top: int = 3) -> Dict[str, Any]:
    """Summarise log records.

    Returns the total number of records, a count per ``level`` value and the
    ``top`` slowest records ordered by ``duration_ms`` descending.
    """
    records = list(records)
    levels: Counter = Counter()
    for record in records:
        level = record.get("level")
        if level is not None:
            levels[str(level)] += 1

    timed = [r for r in records if isinstance(r.get("duration_ms"), (int, float))]
    slowest = sorted(timed, key=lambda r: r["duration_ms"], reverse=True)[: max(top, 0)]

    return {
        "total": len(records),
        "levels": dict(levels),
        "slowest": slowest,
    }
