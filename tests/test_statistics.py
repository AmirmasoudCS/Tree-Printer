import json

from tree_printer.cli import run


def test_stats_respects_filters(tmp_path, capsys):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("abc")
    (tmp_path / "skip.log").write_text("ignored")
    run([str(tmp_path), "--stats", "--format", "json", "--ignore", "*.log"])
    assert json.loads(capsys.readouterr().out) == {
        "files": 1, "directories": 1, "total_bytes": 3, "extensions": {".py": 1}
    }
