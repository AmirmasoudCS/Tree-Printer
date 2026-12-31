import pytest

from tree_printer.printer import TreePrinter


def test_unreadable_directory_does_not_stop_other_entries(tmp_path, monkeypatch, capsys):
    blocked = tmp_path / "blocked"
    blocked.mkdir()
    (tmp_path / "keep.txt").write_text("")
    original = type(tmp_path).iterdir

    def iterdir(path):
        if path == blocked:
            raise PermissionError("access denied")
        return original(path)

    monkeypatch.setattr(type(tmp_path), "iterdir", iterdir)
    root = TreePrinter(root_path=tmp_path).build_tree()
    assert [node.name for node in root.children] == ["blocked", "keep.txt"]
    assert "cannot read" in capsys.readouterr().err


def test_directory_symlink_is_not_followed(tmp_path):
    link = tmp_path / "cycle"
    try:
        link.symlink_to(tmp_path, target_is_directory=True)
    except OSError:
        pytest.skip("Symlinks unavailable")
    root = TreePrinter(root_path=tmp_path).build_tree()
    assert len(root.children) == 1
    assert root.children[0].children == []


def test_broken_link_warns(tmp_path, capsys):
    try:
        (tmp_path / "broken").symlink_to(tmp_path / "missing")
    except OSError:
        pytest.skip("Symlinks unavailable")
    TreePrinter(root_path=tmp_path).build_tree()
    assert "broken link" in capsys.readouterr().err
