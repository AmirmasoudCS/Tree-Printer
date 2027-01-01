import io

from rich.console import Console

from tree_printer.browser import browse
from tree_printer.models import TreeNode


def test_browser_toggles_directory():
    root = TreeNode("root", True, children=[TreeNode("src", True, children=[TreeNode("main.py", False)])])
    commands = iter(["2", "2", "q"])
    output = io.StringIO()
    browse(root, Console(file=output, width=80), lambda _: next(commands))
    assert output.getvalue().count("main.py") == 1
