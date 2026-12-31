import json

from tree_printer.cli import run


def test_json_export_to_file(tmp_path):
    (tmp_path / "main.py").write_text("")
    output = tmp_path / "tree.json"
    run([str(tmp_path), "--format", "json", "--output", str(output)])
    tree = json.loads(output.read_text(encoding="utf-8"))
    assert tree["is_dir"] is True
    assert any(child["name"] == "main.py" for child in tree["children"])


def test_json_export_to_stdout(tmp_path, capsys):
    run([str(tmp_path), "--format", "json"])
    assert json.loads(capsys.readouterr().out)["children"] == []
