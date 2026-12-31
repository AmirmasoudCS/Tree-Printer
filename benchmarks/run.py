"""Benchmark tree construction on a deterministic temporary directory tree."""

import argparse
import cProfile
import json
import platform
import pstats
import statistics
import tempfile
import time
import tracemalloc
from pathlib import Path

from tree_printer.printer import TreePrinter


def make_fixture(root, count):
    for index in range(count):
        directory = root / f"group_{index // 100:04d}"
        directory.mkdir(exist_ok=True)
        (directory / f"file_{index:07d}.txt").touch()


def benchmark(root, repeats):
    printer = TreePrinter(root, show_size=True)
    samples = []
    for _ in range(repeats):
        start = time.perf_counter()
        printer.build_tree()
        samples.append(time.perf_counter() - start)
    tracemalloc.start()
    printer.build_tree()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    profiler = cProfile.Profile()
    profiler.runcall(printer.build_tree)
    stats = pstats.Stats(profiler)
    functions = sorted(stats.stats.items(), key=lambda item: item[1][3], reverse=True)[:12]
    return {
        "seconds": statistics.median(samples),
        "samples": samples,
        "peak_bytes": peak,
        "profile": [
            {"function": f"{Path(key[0]).name}:{key[1]}:{key[2]}", "cumulative_seconds": value[3]}
            for key, value in functions
        ],
    }


def chart(rows, memory=False):
    width, height = 760, 110 + 65 * len(rows)
    metric = "peak_bytes" if memory else "seconds"
    title = "Peak Python allocations" if memory else "Tree construction time"
    subtitle = "KiB - lower is better" if memory else "Median seconds - lower is better"
    maximum = max(row[metric] for row in rows) or 1
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" rx="18" fill="#111827"/>',
        '<g font-family="Arial, sans-serif" fill="#e5e7eb">',
        f'<text x="28" y="38" font-size="23" font-weight="bold">{title}</text>',
        f'<text x="28" y="62" font-size="13" fill="#9ca3af">{subtitle}</text>',
    ]
    for index, row in enumerate(rows):
        y = 88 + index * 65
        length = max(2, int(465 * row[metric] / maximum))
        value = f'{row["peak_bytes"] / 1024:.0f} KiB' if memory else f'{row["seconds"]:.3f}s'
        color = "#a78bfa" if memory else "#38bdf8"
        parts.extend([
            f'<text x="28" y="{y + 22}" font-size="15">{row["files"]:,} files</text>',
            f'<rect x="150" y="{y}" width="{length}" height="32" rx="6" fill="{color}"/>',
            f'<text x="{160 + length}" y="{y + 22}" font-size="14">{value}</text>',
        ])
    return "\n".join(parts + ["</g></svg>"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sizes", type=int, nargs="+", default=[1000, 10000])
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--output", type=Path, default=Path("benchmark-results"))
    parser.add_argument("--figures-dir", type=Path, default=Path("documents/figures"),
                        help="Directory for SVG figures")
    args = parser.parse_args()
    if min(args.sizes) < 1 or args.repeats < 1:
        parser.error("sizes and repeats must be positive")
    rows = []
    with tempfile.TemporaryDirectory() as temporary:
        for count in args.sizes:
            root = Path(temporary) / str(count)
            root.mkdir(exist_ok=True)
            make_fixture(root, count)
            rows.append({"files": count, **benchmark(root, args.repeats)})
    args.output.mkdir(parents=True, exist_ok=True)
    args.figures_dir.mkdir(parents=True, exist_ok=True)
    report = {"python": platform.python_version(), "platform": platform.platform(), "results": rows}
    (args.output / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    (args.figures_dir / "timings.svg").write_text(chart(rows), encoding="utf-8")
    (args.figures_dir / "memory.svg").write_text(chart(rows, memory=True), encoding="utf-8")
    for row in rows:
        print(f'{row["files"]:,} files: {row["seconds"]:.4f}s, peak {row["peak_bytes"] / 1024:.0f} KiB')


if __name__ == "__main__":
    main()
