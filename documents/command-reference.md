# Command reference

Usage:

```text
tree-printer [PATH] [OPTIONS]
```

`tp` is an equivalent command name. If `PATH` is omitted, Tree Printer uses the current directory.

Terminal text output streams as directories are visited. JSON, file output, the browser and summary modes build the selected tree in memory.

| Option | Alias | Value | Purpose |
| --- | --- | --- | --- |
| `--max-depth` | `-md` | integer | Limit rendered depth |
| `--show-hidden` | `-sh` | flag | Include hidden entries |
| `--dirs-only` | `-do` | flag | Show directories only |
| `--exclude-dirs` | `-ed` | names... | Exclude directory names |
| `--exclude-files` | `-ef` | names... | Exclude file names |
| `--exclude-suffixes` | `-es` | suffixes... | Exclude file suffixes |
| `--ignore` | `-ig` | patterns... | Exclude matching files and directories |
| `--gitignore` | `-gi` | flag | Apply the root `.gitignore` |
| `--sort` | `-st` | `name`, `size`, `modified` | Select ordering |
| `--size` | `-s` | flag | Show file sizes |
| `--modified` | `-m` | flag | Show modification times |
| `--icons` | `-i` | flag | Show icons |
| `--theme` | `-th` | theme name | Select a color theme |
| `--no-color` | `-nc` | flag | Disable terminal colors |
| `--output` | `-o` | file | Write the selected output to a file |
| `--format` | none | `text`, `json` | Select output format, defaulting to `text` |
| `--config` | none | file | Read project settings from JSON |
| `--browse` | none | flag | Open the interactive terminal browser |
| `--stats` | none | flag | Summarize file counts, sizes and extensions |
| `--compare` | none | snapshot file | Compare the current tree with a JSON snapshot |
| `--git-status` | none | flag | Report tracked, untracked and modified Git paths |
| `--version` | `-v` | flag | Print the installed version |

## Ignore pattern details

`--ignore` accepts multiple values after one flag. Patterns use filename-style matching: `*` matches any sequence, `?` matches one character, and bracket expressions match a character set. Each pattern is checked against the entry name and the root-relative path, using `/` as the path separator. Matching directories are pruned before their children are visited.

The existing exact-name and suffix filters remain available and unchanged. The default exclude lists also remain active.

## Output formats

`--format json` emits a JSON tree to the terminal or to the file supplied with `--output`. Each node includes `name`, `is_dir`, `size`, `modified`, and `children`. Metadata is null when unavailable or not requested. See the [JSON example](examples.md#json-export).

`--stats`, `--compare`, and `--git-status` also accept `--format json` and `--output FILE`. These modes and `--browse` are mutually exclusive. The browser accepts a directory number to toggle it and `q` to quit. It builds the tree in memory and cannot be combined with JSON output or `--output`.

`--stats` counts visible descendants, excluding the root. `--compare` reports added, removed and changed relative paths using metadata recorded in the snapshot. Directory timestamp changes may appear. Use the same filters and depth when creating and comparing snapshots.

`--git-status` requires Git and a working tree. Modified paths include staged changes and deletions. A tracked path may also be modified. Git's ignore rules apply independently of Tree Printer's display filters.

## Project configuration

Tree Printer loads `.tree-printer.json` from the selected root automatically. Use `--config FILE` to select another file relative to the current working directory. Explicit CLI options override file settings.

Supported keys are `theme`, `sort`, `max_depth`, `show_hidden`, `dirs_only`, `size`, `modified`, `icons`, `no_color`, `gitignore`, `ignore`, `exclude_dirs`, `exclude_files`, and `exclude_suffixes`. Boolean keys accept JSON booleans, depth accepts an integer, and filter lists accept arrays of strings. Theme and sort values match the CLI choices. Invalid settings produce a CLI error. See the [starter configuration](examples.md#reusable-configuration).
