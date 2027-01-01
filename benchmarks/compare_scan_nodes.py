"""Compare the working scandir implementation with a Git revision."""

import argparse
import statistics
import subprocess
import tempfile
import time
import types
from pathlib import Path

from benchmarks.workloads import make_workload
from tree_printer.scandir_printer import ScandirPrinter


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", default="HEAD^", help="Git revision to compare against")
    args = parser.parse_args()
    source = subprocess.check_output(
        ["git", "show", f"{args.baseline}:tree_printer/scandir_printer.py"], text=True
    )
    baseline = types.ModuleType("tree_printer.baseline_scandir")
    baseline.__package__ = "tree_printer"
    exec(compile(source, "baseline_scandir.py", "exec"), baseline.__dict__)
    with tempfile.TemporaryDirectory() as temporary:
        for shape in ("flat", "deep", "balanced"):
            root = Path(temporary) / shape
            root.mkdir()
            make_workload(root, 3000, shape, 1024)
            printers = [cls(root, show_size=True) for cls in
                        (baseline.ScandirPrinter, ScandirPrinter)]
            a, b = (printer.build_tree() for printer in printers)
            if a != b:
                def difference(left, right):
                    if (left.name, left.is_dir, left.size, left.modified) != (right.name, right.is_dir, right.size, right.modified):
                        return (left.name, left.size, left.modified, right.name, right.size, right.modified)
                    if len(left.children) != len(right.children):
                        return (left.name, len(left.children), len(right.children))
                    return next((d for x, y in zip(left.children, right.children) if (d := difference(x, y))), None)
                raise AssertionError(f"Trees differ: {difference(a, b)}")
            samples = [[], []]
            for _ in range(5):
                for index, printer in enumerate(printers):
                    start = time.perf_counter()
                    printer.build_tree()
                    samples[index].append(time.perf_counter() - start)
            before, after = map(statistics.median, samples)
            print(f"{shape}: {before:.4f}s -> {after:.4f}s ({(1-after/before)*100:.1f}% faster)")


if __name__ == "__main__":
    main()
