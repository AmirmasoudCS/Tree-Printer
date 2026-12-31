# Development guide

## Setup

Tree Printer supports Python 3.10 and newer.

```bash
git clone https://github.com/AmirmasoudCS/Tree-Printer.git
cd Tree-Printer
python -m pip install -e ".[dev]"
```

## Checks

Run the full test suite:

```bash
python -m pytest
```

Run the CI checks for Python errors and settings formatting.

```bash
ruff check --select E9,F63,F7,F82 tree_printer tests
ruff format --check tree_printer/settings.py
```

## Releasing

Verify tests and package checks on the release commit, then create and push a version tag such as `v1.2.3`. The release workflow builds distributions, creates a GitHub release, and publishes to PyPI. Verify the workflow and published package afterward.

Run coverage:

```bash
python -m pytest --cov=tree_printer --cov-report=term-missing
```

Build and validate packages:

```bash
python -m build
python -m twine check dist/*
```

Before committing, review `git status`, run the tests, and inspect `git diff --check`. Do not commit generated distributions, credentials, or temporary files.

## Layout

- `tree_printer/`: CLI, tree construction, formatting, and configuration.
- `tests/`: pytest coverage for CLI parsing, printing, and formatting.
- `documents/`: user and contributor documentation.
- `images/`: project artwork and command-output previews.
