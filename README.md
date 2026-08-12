# logstat

A small Python CLI that summarises newline-delimited JSON (`.jsonl`) log files:
total record count, a count per `level`, and the N slowest records by `duration_ms`.

## Install

```bash
pip install -e ".[dev]"
```

## Usage

```bash
python -m logstat logs.jsonl --top 3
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

Slowest 3 record(s)
duration_ms  message
-----------  -------
        340  boom
         78  done
         12  start
```

The CLI exits with status 1 and prints a clear message to stderr if the file is
missing or a line is not valid JSON.

## Tests

```bash
pytest
```
