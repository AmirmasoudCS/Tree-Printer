import argparse
import json
from dataclasses import asdict
from pathlib import Path
from .settings import load_settings
from .browser import browse
from .statistics import tree_statistics
from .comparison import compare_snapshot
from .git_status import git_file_status
#from rich_argparse import RichHelpFormatter
from importlib.metadata import version
from rich.console import Console
from .themes import THEMES
__version__ = version("directory-tree-printer")
from .scandir_printer import ScandirPrinter as TreePrinter
from .formatter import TreeFormatter


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate and print directory tree structures"
    )
    parser.add_argument("--config", type=Path, help="Read settings from a JSON file")
    parser.add_argument("--browse", action="store_true", help="Open the interactive tree browser")
    parser.add_argument("--stats", action="store_true", help="Summarize files, directories and sizes")
    parser.add_argument("--compare", type=Path, help="Compare with a JSON tree snapshot")
    parser.add_argument("--git-status", action="store_true", help="Summarize Git file status")
    parser.add_argument("--format", choices=["text", "json"], default="text", help="Output format")
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Root directory to generate the tree on"
    )
    parser.add_argument(
        "--max-depth",
        "-md",
        type=int,
        default=None,
        help="Maximum directory depth that will be generated"
    )
    parser.add_argument(
        "--output",
        "-o",
        help = "Write tree output to a file instead of printing"
    )
    parser.add_argument(
        "--show-hidden",
        "-sh",
        action="store_true",
        help="Include hidden files and directories"
    )
    parser.add_argument(
        "--dirs-only",
        "-do",
        action="store_true",
        help="Show directories only"
    )
    parser.add_argument(
        "--exclude-dirs",
        "-ed",
        nargs="+",
        default=None,
        help="Exclude directories by name"
    )
    parser.add_argument(
        "--exclude-files",
        "-ef",
        nargs="+",
        default=None,
        help="Exclude files by name"
    )
    parser.add_argument(
        "--exclude-suffixes",
        "-es",
        nargs="+",
        default=None,
        help="Exclude files by suffixes"
    )
    parser.add_argument(
        "--size",
        "-s",
        action="store_true",
        help="Show file size"
    )
    parser.add_argument(
        "--modified",
        "-m",
        action="store_true",
        help="Show last modified time"
    )
    parser.add_argument(
        "--icons",
        "-i",
        action="store_true",
        help="Show icons next to files and directories"
    )
    parser.add_argument(
        "--sort",
        "-st",
        choices=["name", "size", "modified"],
        default = "name",
        help = "Sort files by name, size or modified date"
    )
    parser.add_argument(
        "--version",
        "-v",
        action="version",
        version=f"tree-printer {__version__}"
    )
    parser.add_argument(
        "--theme",
        "-th",
        default="default",
        choices=THEMES.keys(),
        help = "Choose the color theme"
    )
    parser.add_argument(
        "--no-color",
        "-nc",
        action="store_true",
        help="Disable colored output"
    )
    parser.add_argument(
        "--gitignore",
        "-gi",
        action="store_true",
        help="Respect .gitignore file patterns"
    )
    parser.add_argument(
        "--ignore",
        "-ig",
        nargs="+",
        default=None,
        help="Ignore files and directories matching one or more patterns"
    )
    return parser


def run(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    if sum(bool(x) for x in (args.browse, args.stats, args.compare, args.git_status)) > 1:
        parser.error("choose only one of --browse, --stats, --compare and --git-status")
    if args.browse and (args.output or args.format != "text"):
        parser.error("--browse cannot be combined with --output or JSON format")
    config_path = args.config or Path(args.path) / ".tree-printer.json"
    if args.config or config_path.exists():
        try:
            settings = load_settings(config_path)
            if settings.get("theme", "default") not in THEMES:
                raise ValueError("unknown theme")
            if settings.get("sort", "name") not in ("name", "size", "modified"):
                raise ValueError("invalid sort")
        except (OSError, ValueError) as error:
            parser.error(f"cannot load configuration {config_path}: {error}")
        # Parse explicit arguments separately so even explicit default values win.
        for action in parser._actions:
            action.default = argparse.SUPPRESS
        explicit = parser.parse_args(argv)
        vars(args).update(settings)
        vars(args).update(vars(explicit))
    if args.git_status:
        try:
            status = git_file_status(args.path)
        except (OSError, ValueError) as error:
            parser.error(f"cannot read Git status: {error}")
        content = json.dumps(status, indent=2) if args.format == "json" else "\n".join(
            f"{kind}: {path}" for kind, paths in status.items() for path in paths
        )
        if args.output:
            Path(args.output).write_text(content, encoding="utf-8")
            print(f"Tree written into {args.output}")
        else:
            print(content)
        return
    printer = TreePrinter(
                        root_path=args.path,
                        show_hidden=args.show_hidden,
                        dirs_only=args.dirs_only,
                        exclude_dirs=args.exclude_dirs,
                        exclude_files=args.exclude_files,
                        exclude_suffixes=args.exclude_suffixes,
                        ignore_patterns=args.ignore,
                        show_size=args.size or args.stats or bool(args.compare),
                        show_modified=args.modified or bool(args.compare),
                        sort_by=args.sort,
                        use_gitignore=args.gitignore
                        )
    formatter = TreeFormatter(show_icons=args.icons, theme_name=args.theme)
    if args.browse:
        browse(printer.build_tree(max_depth=args.max_depth), Console(no_color=args.no_color))
        return
    if args.format == "text" and not args.output and not args.stats and not args.compare:
        console = Console(no_color=args.no_color)
        for line in formatter.iter_format(printer.iter_entries(max_depth=args.max_depth)):
            console.print(line)
        return
    tree = printer.build_tree(max_depth=args.max_depth)
    if args.compare:
        try:
            changes = compare_snapshot(args.compare, tree)
        except (OSError, ValueError) as error:
            parser.error(f"cannot compare snapshot: {error}")
        content = json.dumps(changes, indent=2) if args.format == "json" else "\n".join(
            f"{kind}: {path}" for kind, paths in changes.items() for path in paths
        ) or "No changes"
        if args.output:
            Path(args.output).write_text(content, encoding="utf-8")
            print(f"Tree written into {args.output}")
        else:
            print(content)
        return
    if args.stats:
        stats = tree_statistics(tree)
        content = json.dumps(stats, indent=2) if args.format == "json" else (
            f"Files: {stats['files']}\nDirectories: {stats['directories']}\n"
            f"Total bytes: {stats['total_bytes']}\nExtensions: {stats['extensions']}"
        )
        if args.output:
            Path(args.output).write_text(content, encoding="utf-8")
            print(f"Tree written into {args.output}")
        else:
            print(content)
        return
    if args.format == "json":
        content = json.dumps(asdict(tree), indent=2, ensure_ascii=False)
        if args.output:
            Path(args.output).write_text(content, encoding="utf-8")
            print(f"Tree written into {args.output}")
        else:
            print(content)
        return
    lines = formatter.format(tree, max_depth=args.max_depth)
    if args.output:
        text_lines = [line.plain for line in lines]
        with open(args.output, "w", encoding="utf-8") as file:
            file.write("\n".join(text_lines))
        print(f"Tree written into {args.output}")
    else:
        console = Console(no_color=args.no_color)
        for line in lines:
            console.print(line)
