# Tree Printer examples

These examples use `tp`, the short form of the installed `tree-printer` command. Replace `tp` with `tree-printer` when preferred.

Text printed to the terminal streams automatically. Use `--output` to save a tree or report to a file.

## Basic tree

```bash
tp . --no-color
```

Example output:

```text
project
├── README.md
├── pyproject.toml
└── src
    └── main.py
```

## Focus on a project area

```bash
tp path/to/project/src --max-depth 2 --no-color
tp . --dirs-only --no-color
tp . --show-hidden --no-color
```

`--max-depth` limits the rendered depth. `--dirs-only` removes files from the result, while `--show-hidden` includes dot-prefixed entries.

## Ignore generated content

Quote patterns so the shell passes them unchanged:

```bash
tree-printer --ignore "output*"
tp . --ignore "*.log" "cache" "src/generated.py" --no-color
```

`--ignore` accepts one or more patterns. A pattern is matched against an entry name and its path relative to the selected root. `*`, `?`, and bracket expressions are supported. If a directory matches, the directory and everything below it are omitted.

For example, given:

```text
project/
├── cache/
├── output.txt
├── src/
│   ├── generated.py
│   └── main.py
└── README.md
```

this command:

```bash
tp project --ignore "output*" "cache" "src/generated.py" --no-color
```

prints:

```text
project
├── README.md
└── src
    └── main.py
```

## Respect `.gitignore`

```bash
tp . --gitignore --no-color
```

This reads `.gitignore` from the selected root. Direct `--ignore` patterns and `.gitignore` filtering can be used together.

## Metadata, sorting, and themes

```bash
tp . --size --sort size
tp . --modified --sort modified
tp . --icons --theme sunset
```

Use `--no-color` for logs, CI output, and documentation captures.

## Save a tree

For structured output, use `tp . --format json --output tree.json`. Omit `--output` to print JSON to the terminal. Each node contains `name`, `is_dir`, `size`, `modified`, and `children`.

```bash
tp . --no-color --output tree.txt
```

The file contains plain text tree lines. Existing files at that path are overwritten.

## JSON export

Print a structured tree for use in scripts.

```bash
tp project --format json
```

For a project containing only `main.py`, the result looks like this.

```json
{
  "name": "project",
  "is_dir": true,
  "size": null,
  "modified": null,
  "children": [
    {
      "name": "main.py",
      "is_dir": false,
      "size": null,
      "modified": null,
      "children": []
    }
  ]
}
```

Save the result to a file and include file sizes with `tp project --format json --size --output tree.json`.

## Interactive browser

```bash
tp project --browse
```

Enter the number beside a directory to expand or collapse it. Enter `q` to quit. The browser respects filters, sorting and depth limits and builds the tree in memory. It cannot be combined with JSON or file output.

## Directory statistics

```bash
tp project --stats
tp project --stats --format json --output stats.json
```

The summary counts visible descendants and excludes the root. It includes file and directory counts, total file bytes and counts by extension. Files without an extension appear under `(none)`.

## Compare snapshots

Save the snapshot outside the project so it does not appear in the comparison.

```bash
tp project --format json --size --modified --output snapshot.json
tp project --compare snapshot.json
tp project --compare snapshot.json --format json
```

The report lists added, removed and changed paths. Changes use metadata recorded in the snapshot, including directory timestamps. Use the same filters and depth for both commands.

## Git status

```bash
tp project --git-status
tp project --git-status --format json --output status.json
```

Git must be installed. The report lists tracked, untracked and modified paths. Modified includes staged changes and deletions. Git's ignore rules apply independently of Tree Printer's filters.

## Reusable configuration

Place `.tree-printer.json` in the selected project root.

```text
my-project/
├── .tree-printer.json
├── src/
└── README.md
```

```json
{
  "theme": "sunset",
  "sort": "name",
  "max_depth": 2,
  "icons": true,
  "ignore": ["output*", "*.log"],
  "gitignore": true
}
```

```bash
tp my-project
tp my-project --theme default --sort size
tp my-project --config path/to/settings.json
```

Explicit CLI options override the corresponding settings. An explicit `--config` replaces automatic discovery. See the [command reference](command-reference.md#project-configuration) for supported keys.

## Common edge cases

- No path means the current directory (`.`).
- Patterns are case-sensitive on case-sensitive filesystems.
- `--ignore` requires at least one pattern; an omitted value is a CLI error.
- Hidden entries remain excluded unless `--show-hidden` is supplied.
- The selected root itself is always the tree root; ignore matching applies to entries below it.
