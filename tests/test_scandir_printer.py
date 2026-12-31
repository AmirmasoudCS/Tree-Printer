import pytest

from tree_printer.printer import TreePrinter
from tree_printer.scandir_printer import ScandirPrinter


@pytest.mark.parametrize("sort_by", ["name", "size", "modified"])
@pytest.mark.parametrize("depth", [None, 0, 1])
def test_scandir_matches_existing_tree(tmp_path, sort_by, depth):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("hello")
    (tmp_path / "src" / "output.log").write_text("ignored")
    (tmp_path / ".hidden").write_text("hidden")
    (tmp_path / "README.md").write_text("readme")
    options = dict(show_size=True, show_modified=True, sort_by=sort_by, ignore_patterns=["*.log"])
    expected = TreePrinter(tmp_path, **options).build_tree(max_depth=depth)
    actual = ScandirPrinter(tmp_path, **options).build_tree(max_depth=depth)
    assert actual == expected
