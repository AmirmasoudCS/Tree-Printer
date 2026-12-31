# Command reference

Usage:

```text
tree-printer [PATH] [OPTIONS]
```

`tp` is an equivalent command name. If `PATH` is omitted, Tree Printer uses the current directory.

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
| `--output` | `-o` | file | Write plain text to a file |
| `--format` | none | `text`, `json` | Select output format, defaulting to `text` |
| `--config` | none | file | Read project settings from JSON |
| `--version` | `-v` | flag | Print the installed version |

## Ignore pattern details

`--ignore` accepts multiple values after one flag. Patterns use filename-style matching: `*` matches any sequence, `?` matches one character, and bracket expressions match a character set. Each pattern is checked against the entry name and the root-relative path, using `/` as the path separator. Matching directories are pruned before their children are visited.

The existing exact-name and suffix filters remain available and unchanged. The default exclude lists also remain active.

## Output formats

`--format json` emits a JSON tree to the terminal or to the file supplied with `--output`. Each node includes `name`, `is_dir`, `size`, `modified`, and `children`. Metadata is null when unavailable or not requested. See the [JSON example](examples.md#json-export).
