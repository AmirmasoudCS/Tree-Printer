"""Measure formatting a complete tree versus consuming streamed lines."""

import argparse
import tempfile
import time
import tracemalloc
from pathlib import Path

from benchmarks.workloads import make_workload
from tree_printer.formatter import TreeFormatter
from tree_printer.scandir_printer import ScandirPrinter


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--files", type=int, default=3000)
    args = parser.parse_args()
    if args.files < 1:
        parser.error("files must be positive")
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        make_workload(root, args.files, "balanced", 0)
        printer, formatter = ScandirPrinter(root), TreeFormatter()
        for name, render in [
            ("tree", lambda: iter(formatter.format(printer.build_tree()))),
            ("stream", lambda: formatter.iter_format(printer.iter_entries())),
        ]:
            tracemalloc.start()
            start = time.perf_counter()
            lines = render()
            next(lines, None)
            first = time.perf_counter() - start
            count = sum(1 for _ in lines) + 1
            elapsed = time.perf_counter() - start
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            print(f"{name}: {count} lines, first {first:.4f}s, total {elapsed:.4f}s, peak {peak / 1024:.0f} KiB")


if __name__ == "__main__":
    main()
