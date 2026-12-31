# Project configuration

Place `.tree-printer.json` in the directory you want to print. Tree Printer loads it automatically when that directory is the selected root.

```text
my-project/
├── .tree-printer.json
├── src/
└── README.md
```

Start with this configuration.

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

Run `tp my-project` to use these settings. Explicit command-line options override the corresponding setting, for example `tp my-project --theme default --sort size`.

Use `tp my-project --config path/to/settings.json` to select another file. An explicit file replaces automatic discovery. Paths passed to `--config` are relative to the current working directory.

## Supported settings

Use the long option name with hyphens replaced by underscores. Boolean options accept JSON `true` or `false`, `max_depth` accepts an integer, and `ignore`, `exclude_dirs`, `exclude_files`, and `exclude_suffixes` accept arrays of strings. `theme` and `sort` accept the same values as the CLI. The boolean CLI flags enable their setting when supplied.

Invalid JSON, unknown settings, and incorrect types produce a command-line error. See the [command reference](command-reference.md) for the available options.
