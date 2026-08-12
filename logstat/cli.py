"""Command line interface for logstat."""

from __future__ import annotations

import argparse
import contextlib
import json
import sys
from collections.abc import Iterator
from typing import IO, Any

from logstat.stats import summarise

STDIN_ARG = "-"


@contextlib.contextmanager
def _open(path: str) -> Iterator[IO[str]]:
    if path == STDIN_ARG:
        yield sys.stdin
        return
    try:
        handle = open(path, encoding="utf-8")
    except FileNotFoundError:
        raise ValueError(f"file not found: {path}") from None
    except OSError as exc:
        raise ValueError(f"could not read {path}: {exc}") from exc
    try:
        yield handle
    finally:
        handle.close()


def iter_records(path: str, skip_invalid: bool = False) -> Iterator[dict[str, Any]]:
    """Yield newline-delimited JSON records from ``path`` (``-`` for stdin).

    Lines are read lazily so large files are never held in memory. Raises
    ``ValueError`` with a readable message for unreadable files and, unless
    ``skip_invalid`` is set, for malformed lines. Skipped lines are reported on
    stderr.
    """
    with _open(path) as handle:
        for number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                problem = f"{path}:{number}: invalid JSON: {exc.msg}"
            else:
                if isinstance(record, dict):
                    yield record
                    continue
                problem = f"{path}:{number}: expected a JSON object"
            if not skip_invalid:
                raise ValueError(problem)
            print(f"warning: skipping {problem}", file=sys.stderr)


def read_records(path: str, skip_invalid: bool = False) -> list[dict[str, Any]]:
    """Eagerly read all records from ``path``. See :func:`iter_records`."""
    return list(iter_records(path, skip_invalid=skip_invalid))


def _format_duration(value: float | None) -> str:
    if value is None:
        return "-"
    return f"{value:.1f}" if value % 1 else str(int(value))


def format_summary(summary: dict[str, Any]) -> str:
    levels = summary["levels"]
    width = max([10] + [len(level) + 1 for level in levels])
    lines = [
        f"Total records: {summary['total']}",
        "",
        f"{'Level':<{width}} Count",
        f"{'-----':<{width}} -----",
    ]
    if levels:
        for level, count in sorted(levels.items(), key=lambda item: (-item[1], item[0])):
            lines.append(f"{level:<{width}} {count}")
    else:
        lines.append("(none)")

    durations = summary["durations"]
    if durations["count"]:
        stats = " ".join(
            f"{name}={_format_duration(durations[key])}"
            for name, key in (("min", "min"), ("p50", "p50"), ("mean", "mean"), ("p95", "p95"), ("max", "max"))
        )
        lines += ["", f"duration_ms over {durations['count']} record(s): {stats}"]

    lines += ["", f"Slowest {len(summary['slowest'])} record(s)", "duration_ms  message", "-----------  -------"]
    if summary["slowest"]:
        for record in summary["slowest"]:
            message = record.get("message", record.get("msg", ""))
            lines.append(f"{record['duration_ms']:>11}  {message}")
    else:
        lines.append("(none)")
    return "\n".join(lines)


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="logstat", description="Summarise newline-delimited JSON log files.")
    parser.add_argument("file", help="path to a .jsonl log file, or - for stdin")
    parser.add_argument("--top", type=int, default=3, help="number of slowest records to show (default: 3)")
    parser.add_argument(
        "--level", action="append", metavar="LEVEL", help="only include records with this level (repeatable)"
    )
    parser.add_argument("--skip-invalid", action="store_true", help="warn about malformed lines instead of failing")
    parser.add_argument("--json", action="store_true", help="print the summary as JSON")
    args = parser.parse_args(argv)
    if args.top < 0:
        parser.error("--top must be zero or greater")
    return args


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    wanted = {level.upper() for level in args.level} if args.level else None

    try:
        records = [
            record
            for record in iter_records(args.file, skip_invalid=args.skip_invalid)
            if wanted is None or str(record.get("level", "")).upper() in wanted
        ]
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    summary = summarise(records, top=args.top)
    print(json.dumps(summary, indent=2) if args.json else format_summary(summary))
    return 0
