"""Command line interface for logstat."""

import argparse
import json
import sys
from typing import Any, Dict, List, Optional

from logstat.stats import summarise


def read_records(path: str) -> List[Dict[str, Any]]:
    """Read newline-delimited JSON records from ``path``.

    Raises ``ValueError`` with a readable message for unreadable files or
    malformed lines.
    """
    try:
        with open(path, "r", encoding="utf-8") as handle:
            lines = handle.readlines()
    except FileNotFoundError:
        raise ValueError(f"file not found: {path}")
    except OSError as exc:
        raise ValueError(f"could not read {path}: {exc}")

    records = []
    for number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{number}: invalid JSON: {exc.msg}")
        if not isinstance(record, dict):
            raise ValueError(f"{path}:{number}: expected a JSON object")
        records.append(record)
    return records


def format_summary(summary: Dict[str, Any]) -> str:
    lines = [f"Total records: {summary['total']}", "", "Level      Count", "-----      -----"]
    levels = summary["levels"]
    if levels:
        for level, count in sorted(levels.items(), key=lambda item: (-item[1], item[0])):
            lines.append(f"{level:<10} {count}")
    else:
        lines.append("(none)")

    lines += ["", f"Slowest {len(summary['slowest'])} record(s)", "duration_ms  message", "-----------  -------"]
    if summary["slowest"]:
        for record in summary["slowest"]:
            message = record.get("message", record.get("msg", ""))
            lines.append(f"{record['duration_ms']:>11}  {message}")
    else:
        lines.append("(none)")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="logstat", description="Summarise newline-delimited JSON log files.")
    parser.add_argument("file", help="path to a .jsonl log file")
    parser.add_argument("--top", type=int, default=3, help="number of slowest records to show (default: 3)")
    args = parser.parse_args(argv)

    try:
        records = read_records(args.file)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(format_summary(summarise(records, top=args.top)))
    return 0
