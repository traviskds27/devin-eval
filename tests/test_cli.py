import json

import pytest

from logstat.cli import main


def write(tmp_path, name, lines):
    path = tmp_path / name
    path.write_text("".join(line + "\n" for line in lines), encoding="utf-8")
    return path


def test_cli_normal_input(tmp_path, capsys):
    path = write(
        tmp_path,
        "logs.jsonl",
        [
            json.dumps({"level": "INFO", "duration_ms": 12, "message": "start"}),
            json.dumps({"level": "ERROR", "duration_ms": 340, "message": "boom"}),
            json.dumps({"level": "INFO", "duration_ms": 78, "message": "done"}),
        ],
    )
    assert main([str(path), "--top", "2"]) == 0
    out = capsys.readouterr().out
    assert "Total records: 3" in out
    assert "INFO       2" in out
    assert "boom" in out


def test_cli_empty_file(tmp_path, capsys):
    path = write(tmp_path, "empty.jsonl", [])
    assert main([str(path)]) == 0
    out = capsys.readouterr().out
    assert "Total records: 0" in out


def test_cli_malformed_line(tmp_path, capsys):
    path = write(tmp_path, "bad.jsonl", [json.dumps({"level": "INFO"}), "{not json"])
    assert main([str(path)]) == 1
    err = capsys.readouterr().err
    assert "bad.jsonl:2" in err
    assert "invalid JSON" in err


def test_cli_missing_file(tmp_path, capsys):
    assert main([str(tmp_path / "nope.jsonl")]) == 1
    assert "file not found" in capsys.readouterr().err
