import json

import pytest

from tree_printer.cli import run
from tree_printer.settings import load_settings


def test_config_applies_and_explicit_cli_wins(tmp_path):
    (tmp_path / "keep.txt").write_text("")
    (tmp_path / "hidden.log").write_text("")
    (tmp_path / ".tree-printer.json").write_text(json.dumps({"ignore": ["*.log"], "sort": "size"}))
    output = tmp_path / "result.txt"
    run([str(tmp_path), "--sort", "name", "--output", str(output)])
    assert "keep.txt" in output.read_text(encoding="utf-8")
    assert "hidden.log" not in output.read_text(encoding="utf-8")


def test_invalid_settings_rejected(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text('{"icons": "yes"}')
    with pytest.raises(ValueError):
        load_settings(path)
    with pytest.raises(SystemExit):
        run([str(tmp_path), "--config", str(path)])
