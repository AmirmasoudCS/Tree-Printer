import json

from tree_printer.cli import run


def test_compare_reports_changes(tmp_path, capsys):
    root = tmp_path / "project"
    root.mkdir()
    (root / "old.txt").write_text("old")
    (root / "edit.txt").write_text("a")
    snapshot = tmp_path / "snapshot.json"
    run([str(root), "--format", "json", "--size", "--output", str(snapshot)])
    capsys.readouterr()
    (root / "old.txt").unlink()
    (root / "edit.txt").write_text("longer")
    (root / "new.txt").write_text("new")
    run([str(root), "--compare", str(snapshot), "--format", "json"])
    assert json.loads(capsys.readouterr().out) == {
        "added": ["new.txt"], "removed": ["old.txt"], "changed": ["edit.txt"]
    }
