"""A keyboard-driven terminal browser for a directory tree."""

from rich.console import Console
from rich.text import Text


def browse(root, console=None, read=input):
    console = console or Console()
    expanded = {()}
    while True:
        visible = []

        def visit(node, key, depth):
            visible.append((node, key, depth))
            if node.is_dir and key in expanded:
                for index, child in enumerate(node.children):
                    visit(child, key + (index,), depth + 1)

        visit(root, (), 0)
        console.clear()
        for index, (node, key, depth) in enumerate(visible, 1):
            marker = ("−" if key in expanded else "+") if node.is_dir else " "
            console.print(Text(f"{index:>4}  {'  ' * depth}{marker} {node.name}"))
        try:
            command = read("Directory number to toggle, or q to quit: ").strip()
        except (EOFError, KeyboardInterrupt):
            return
        if command.lower() == "q":
            return
        if command.isdigit() and 1 <= int(command) <= len(visible):
            node, key, _ = visible[int(command) - 1]
            if node.is_dir:
                if key in expanded:
                    expanded.remove(key)
                else:
                    expanded.add(key)
