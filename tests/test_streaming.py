import pytest

from tree_printer.formatter import TreeFormatter
from tree_printer.scandir_printer import ScandirPrinter


@pytest.mark.parametrize("depth", [None, -1, 0, 1, 2])
@pytest.mark.parametrize("sort", ["name", "size", "modified"])
def test_stream_matches_tree_format(tmp_path, depth, sort):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("hello")
    (tmp_path / "src" / "skip.log").write_text("ignored")
    (tmp_path / "README.md").write_text("readme")
    printer = ScandirPrinter(tmp_path, show_size=True, sort_by=sort, ignore_patterns=["*.log"])
    formatter = TreeFormatter(show_icons=True)
    expected = formatter.format(printer.build_tree(max_depth=depth), max_depth=depth)
    actual = list(formatter.iter_format(printer.iter_entries(max_depth=depth)))
    assert [(line.plain, line.spans) for line in actual] == [(line.plain, line.spans) for line in expected]
