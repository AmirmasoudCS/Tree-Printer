"""Compare traversal prototypes against the current implementation."""

import argparse
import json
import statistics
import tempfile
import time
import tracemalloc
from pathlib import Path

from benchmarks.workloads import make_workload
from tree_printer.printer import TreePrinter
from tree_printer.scandir_printer import ScandirPrinter


def measure(printer, repeats):
    samples = []
    for _ in range(repeats):
        start = time.perf_counter()
        printer.build_tree()
        samples.append(time.perf_counter() - start)
    tracemalloc.start()
    printer.build_tree()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {"seconds": statistics.median(samples), "peak_bytes": peak, "samples": samples}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sizes", type=int, nargs="+", default=[1000, 3000])
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--output", type=Path, default=Path("benchmark-results/backend-comparison.json"))
    args = parser.parse_args()
    if min(args.sizes) < 1 or args.repeats < 1:
        parser.error("sizes and repeats must be positive")
    results = []
    with tempfile.TemporaryDirectory() as temporary:
        for shape in ("flat", "deep", "balanced"):
            for count in args.sizes:
                root = Path(temporary) / f"{shape}-{count}"
                root.mkdir()
                make_workload(root, count, shape, 0)
                printers = [cls(root, show_size=True) for cls in (TreePrinter, ScandirPrinter)]
                expected = printers[0].build_tree()
                for printer in printers:
                    if printer.build_tree() != expected:
                        raise AssertionError(f"Output differs for {type(printer).__name__}")
                    row = {"shape": shape, "files": count, "backend": type(printer).__name__,
                           **measure(printer, args.repeats)}
                    results.append(row)
                    print(row)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
