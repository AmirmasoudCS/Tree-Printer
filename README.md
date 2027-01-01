# Tree Printer

Tree Printer is a lightweight Python CLI that renders readable directory trees with filtering, sorting, metadata, themes, icons, and output-file support.

![Tree Printer running in a Windows terminal](images/terminal-demo.gif)

The recording shows the real CLI listing the documentation and reporting
directory statistics.

## Install

```bash
pip install directory-tree-printer
```

Or install the checkout with development tools:

```bash
git clone https://github.com/AmirmasoudCS/Tree-Printer.git
cd Tree-Printer
python -m pip install -e ".[dev]"
```

## Quick start

```bash
tree-printer .
tp . --max-depth 2
tp . --ignore "output*" --no-color
```

`tp` is the short command name. For complete examples, expected output, the command reference, and development instructions, see the [project documentation](documents/README.md), especially the [examples guide](documents/examples.md).

## Performance

Benchmarks run on every push. Download the timing charts and JSON profile from the GitHub Actions benchmark run. To measure locally, install `python -m pip install -e ".[benchmark]"` and run `python -m benchmarks.run`. See the [benchmark guide](documents/benchmarks.md) for options and interpretation.

![Tree construction timing chart](documents/figures/timings.svg)

## License

[MIT](LICENSE)
