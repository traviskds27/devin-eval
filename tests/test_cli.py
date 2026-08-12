import io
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
    assert "min=12" in out
    assert "max=340" in out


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


def test_cli_skip_invalid_warns_and_continues(tmp_path, capsys):
    path = write(
        tmp_path,
        "bad.jsonl",
        [json.dumps({"level": "INFO"}), "{not json", "[1, 2]", json.dumps({"level": "WARN"})],
    )
    assert main([str(path), "--skip-invalid"]) == 0
    captured = capsys.readouterr()
    assert "Total records: 2" in captured.out
    assert "bad.jsonl:2" in captured.err
    assert "expected a JSON object" in captured.err


def test_cli_json_output(tmp_path, capsys):
    path = write(
        tmp_path,
        "logs.jsonl",
        [json.dumps({"level": "INFO", "duration_ms": 12, "message": "start"})],
    )
    assert main([str(path), "--json"]) == 0
    summary = json.loads(capsys.readouterr().out)
    assert summary["total"] == 1
    assert summary["levels"] == {"INFO": 1}
    assert summary["durations"]["max"] == 12


def test_cli_level_filter_is_case_insensitive(tmp_path, capsys):
    path = write(
        tmp_path,
        "logs.jsonl",
        [
            json.dumps({"level": "INFO", "message": "a"}),
            json.dumps({"level": "error", "message": "b"}),
            json.dumps({"level": "WARN", "message": "c"}),
        ],
    )
    assert main([str(path), "--level", "error", "--level", "warn", "--json"]) == 0
    summary = json.loads(capsys.readouterr().out)
    assert summary["total"] == 2
    assert summary["levels"] == {"error": 1, "WARN": 1}


def test_cli_reads_stdin(monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps({"level": "INFO"}) + "\n"))
    assert main(["-", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["total"] == 1


def test_cli_rejects_negative_top(tmp_path, capsys):
    path = write(tmp_path, "logs.jsonl", [json.dumps({"level": "INFO"})])
    with pytest.raises(SystemExit) as excinfo:
        main([str(path), "--top", "-1"])
    assert excinfo.value.code == 2
    assert "--top must be zero or greater" in capsys.readouterr().err


def test_cli_handles_long_level_names(tmp_path, capsys):
    path = write(tmp_path, "logs.jsonl", [json.dumps({"level": "CATASTROPHIC", "message": "a"})])
    assert main([str(path)]) == 0
    assert "CATASTROPHIC  1" in capsys.readouterr().out
