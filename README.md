# logstat

A small, dependency-free Python CLI that summarises newline-delimited JSON (`.jsonl`)
log files: total record count, a count per `level`, `duration_ms` statistics, and the
N slowest records.

## Install

```bash
pip install -e ".[dev]"
```

## Usage

```bash
python -m logstat logs.jsonl --top 3
cat logs.jsonl | logstat -            # read from stdin
logstat logs.jsonl --level error      # only ERROR records (case-insensitive, repeatable)
logstat logs.jsonl --json             # machine-readable output
logstat logs.jsonl --skip-invalid     # warn about bad lines instead of failing
```

Given `logs.jsonl`:

```json
{"level": "INFO", "duration_ms": 12, "message": "start"}
{"level": "ERROR", "duration_ms": 340, "message": "boom"}
{"level": "INFO", "duration_ms": 78, "message": "done"}
```

Output:

```
Total records: 3

Level      Count
-----      -----
INFO       2
ERROR      1

duration_ms over 3 record(s): min=12 p50=78 mean=143.3 p95=313.8 max=340

Slowest 3 record(s)
duration_ms  message
-----------  -------
        340  boom
         78  done
         12  start
```

With `--json` the same summary is printed as a JSON object with `total`, `levels`,
`durations` (`count`, `min`, `max`, `mean`, `p50`, `p95`) and `slowest` keys.

Files are streamed line by line, so memory use stays flat regardless of file size.
The CLI exits with status 1 and prints a clear message to stderr if the file is
missing or a line is not valid JSON (unless `--skip-invalid` is used).

## Tests

```bash
ruff check .
pytest
```
