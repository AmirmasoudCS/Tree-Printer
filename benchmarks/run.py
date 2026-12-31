"""Benchmark tree construction on a deterministic temporary directory tree."""

import argparse
import cProfile
import json
import math
import platform
import pstats
import statistics
import tempfile
import time
import tracemalloc
from pathlib import Path

from tree_printer.scandir_printer import ScandirPrinter as TreePrinter
from benchmarks.workloads import make_workload, plot_workloads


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
    rows = sorted(rows, key=lambda row: row["files"])
    width, height = 760, 430
    left, right, top, bottom = 110, 700, 92, 335
    title = "Peak Python allocations" if memory else "Tree construction time"
    unit = "KiB" if memory else "Seconds"
    color = "#8064a2" if memory else "#287c8e"
    values = [row["peak_bytes"] / 1024 if memory else row["seconds"] for row in rows]
    upper = max(values if memory else [max(row.get("samples") or [row["seconds"]]) for row in rows]) or 1
    step = 10 ** math.floor(math.log10(upper))
    ceiling = math.ceil(upper / step * 2) / 2 * step

    def x_pos(index):
        span = rows[-1]["files"] - rows[0]["files"]
        if not span:
            return (left + right) / 2
        return left + 25 + (rows[index]["files"] - rows[0]["files"]) / span * (right - left - 50)

    def y_pos(value):
        return bottom - value / ceiling * (bottom - top)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<g font-family="Arial, Helvetica, sans-serif" fill="#263238">',
        f'<text x="36" y="34" font-size="21" font-weight="bold">{title}</text>',
        '<text x="36" y="57" font-size="13" fill="#52616b">Tree Printer benchmark</text>',
        f'<text x="24" y="216" font-size="14" text-anchor="middle" transform="rotate(-90 24 216)">{unit}</text>',
    ]
    for tick in range(6):
        value = ceiling * tick / 5
        y = y_pos(value)
        parts.extend([
            f'<line x1="{left}" y1="{y:.1f}" x2="{right}" y2="{y:.1f}" stroke="#dce3e7"/>',
            f'<text x="{left - 12}" y="{y + 5:.1f}" text-anchor="end" font-size="13">{value:.3g}</text>',
        ])
    parts.append(f'<path d="M {left} {top} V {bottom} H {right}" fill="none" stroke="#52616b"/>')
    points = " ".join(f"{x_pos(i):.1f},{y_pos(value):.1f}" for i, value in enumerate(values))
    if len(rows) > 1:
        parts.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2"/>')
    for index, (row, value) in enumerate(zip(rows, values)):
        x, y = x_pos(index), y_pos(value)
        if not memory:
            samples = row.get("samples") or [value]
            low, high = y_pos(min(samples)), y_pos(max(samples))
            parts.append(f'<path d="M {x:.1f} {high:.1f} V {low:.1f} M {x-5:.1f} {high:.1f} h 10 M {x-5:.1f} {low:.1f} h 10" stroke="{color}" fill="none"/>')
        parts.extend([
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{color}" stroke="white"/>',
            f'<text x="{x:.1f}" y="{max(top - 9, y - 12):.1f}" text-anchor="middle" font-size="12" fill="{color}">{value:.3g}</text>',
            f'<text x="{x:.1f}" y="{bottom + 21}" text-anchor="middle" font-size="13">{row["files"]:,}</text>',
        ])
    caption = "Peak traced allocation" if memory else "Median; whiskers show minimum and maximum runs"
    parts.extend([
        f'<text x="405" y="383" text-anchor="middle" font-size="14">Number of files</text>',
        f'<text x="380" y="411" text-anchor="middle" font-size="12" fill="#52616b">{caption}</text>',
    ])
    return "\n".join(parts + ["</g></svg>"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sizes", type=int, nargs="+", default=[1000, 10000])
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--shapes", nargs="+", choices=["flat", "deep", "balanced"],
                        default=["flat", "deep", "balanced"])
    parser.add_argument("--file-bytes", nargs="+", type=int, default=[0, 1024])
    parser.add_argument("--output", type=Path, default=Path("benchmark-results"))
    parser.add_argument("--figures-dir", type=Path, default=Path("documents/figures"),
                        help="Directory for SVG figures")
    args = parser.parse_args()
    if min(args.sizes) < 1 or args.repeats < 1 or min(args.file_bytes) < 0:
        parser.error("sizes and repeats must be positive and file bytes nonnegative")
    rows = []
    with tempfile.TemporaryDirectory() as temporary:
        for shape in dict.fromkeys(args.shapes):
            for file_bytes in dict.fromkeys(args.file_bytes):
                for count in dict.fromkeys(args.sizes):
                    root = Path(temporary) / f"{shape}-{file_bytes}-{count}"
                    root.mkdir()
                    make_workload(root, count, shape, file_bytes)
                    rows.append({"shape": shape, "file_bytes": file_bytes, "files": count,
                                 **benchmark(root, args.repeats)})
    args.output.mkdir(parents=True, exist_ok=True)
    args.figures_dir.mkdir(parents=True, exist_ok=True)
    report = {"python": platform.python_version(), "platform": platform.platform(), "results": rows}
    (args.output / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    figure_rows = [r for r in rows if r["shape"] == args.shapes[0] and r["file_bytes"] == args.file_bytes[0]]
    (args.figures_dir / "timings.svg").write_text(chart(figure_rows), encoding="utf-8")
    (args.figures_dir / "memory.svg").write_text(chart(figure_rows, memory=True), encoding="utf-8")
    plot_workloads(rows, args.figures_dir)
    for row in rows:
        print(f'{row["shape"]}, {row["file_bytes"]} B, {row["files"]:,} files: {row["seconds"]:.4f}s, peak {row["peak_bytes"] / 1024:.0f} KiB')


if __name__ == "__main__":
    main()
