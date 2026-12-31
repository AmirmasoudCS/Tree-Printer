# Tree Printer

Tree Printer is a Python command-line tool that renders a readable tree of a directory. It supports filtering, sorting, metadata, themes, icons, output files, and optional `.gitignore` handling.

## Installation

Tree Printer supports Python 3.10 and newer.

```bash
pip install directory-tree-printer
```

For a checkout of this repository:

```bash
git clone https://github.com/AmirmasoudCS/Tree-Printer.git
cd Tree-Printer
pip install -e ".[dev]"
```

The installed commands are `tree-printer` and its shorter alias `tp`.

## Basic usage

With no path argument, the current directory is printed:

```bash
tree-printer .
```

For a project such as `demo/` containing `src/main.py` and `README.md`, the output looks like:

```text
demo
├── README.md
└── src
    └── main.py
```

Useful command patterns:

```bash
tp path/to/project --max-depth 2
tp . --dirs-only
tp . --show-hidden --no-color
tp . --sort size --size
tp . --modified
tp . --icons --theme sunset
tp . --output tree.txt
```

`--output` writes plain text to the named file and prints a confirmation. By default, hidden entries are omitted and output is sorted by name, with directories before files.

## Filtering

The existing exact-name filters accept one or more values:

```bash
tp . --exclude-dirs node_modules .git
tp . --exclude-files secrets.env settings.local
tp . --exclude-suffixes .pyc .log
```

Use `--gitignore` (`-gi`) to apply patterns from the root directory's `.gitignore`:

```bash
tp . --gitignore
```

Use `--ignore` (`-ig`) for shell-style patterns supplied directly on the command line. Multiple patterns are supported; quote patterns so your shell passes them to Tree Printer unchanged:

```bash
tree-printer --ignore "output*"
tp . --ignore "*.log" "cache" "src/generated.py"
```

Patterns are matched against an entry name and its root-relative path. `*`, `?`, and bracket expressions use standard filename-matching behavior. A matching directory and its complete subtree are omitted. Patterns are case-sensitive on case-sensitive platforms, and the option does not alter `.gitignore` behavior unless `--gitignore` is also supplied.

## Command-line options

| Option | Alias | Description |
| --- | --- | --- |
| `--max-depth N` | `-md` | Limit displayed depth |
| `--show-hidden` | `-sh` | Include hidden files and directories |
| `--dirs-only` | `-do` | Show directories only |
| `--exclude-dirs NAMES...` | `-ed` | Exclude directories by exact name |
| `--exclude-files NAMES...` | `-ef` | Exclude files by exact name |
| `--exclude-suffixes SUFFIXES...` | `-es` | Exclude files by suffix |
| `--sort {name,size,modified}` | `-st` | Select ordering |
| `--size` | `-s` | Show file sizes |
| `--modified` | `-m` | Show modification times |
| `--icons` | `-i` | Show icons |
| `--theme NAME` | `-th` | Select a color theme |
| `--no-color` | `-nc` | Disable colored terminal output |
| `--gitignore` | `-gi` | Respect `.gitignore` patterns |
| `--ignore PATTERNS...` | `-ig` | Exclude matching files and directories |
| `--output FILE` | `-o` | Write the tree to a file |
| `--version` | `-v` | Show the installed version |

Run `tree-printer --help` for the complete argparse help text.

## Development and testing

Install the development dependencies, then run the test suite:

```bash
pip install -e ".[dev]"
pytest
pytest --cov=tree_printer --cov-report=term-missing
```

Build and validate a distribution with:

```bash
python -m build
python -m twine check dist/*
```

Tests live in `tests/`; the implementation is in `tree_printer/`. Please run the test suite before opening a pull request.

## Limitations and edge cases

The tool reads the directory tree available to the current user. Inaccessible entries may fail during filesystem inspection. `--max-depth` affects formatting of the rendered tree; filtering is applied while the tree is built. Output files are overwritten if they already exist. The default excludes in `tree_printer/config.py` remain active unless an explicit exclusion list replaces the corresponding default list.

## Project and license

See [CHANGELOG.md](CHANGELOG.md) for release history. This project is distributed under the [MIT License](LICENSE).
