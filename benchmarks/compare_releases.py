"""Compare the pre-optimization release with the current CLI traversal."""

import argparse
import json
import statistics
import subprocess
import sys
import tempfile
import time
import tracemalloc
import types
from pathlib import Path

from benchmarks.workloads import make_workload
from tree_printer.formatter import TreeFormatter
from tree_printer.scandir_printer import ScandirPrinter


def load_baseline(ref):
    """Load the historical modules without changing the working tree."""
    package = "tree_printer_benchmark_baseline"
    module = types.ModuleType(package)
    module.__path__ = []
    sys.modules[package] = module
    for name in (
        "models",
        "config",
        "file_types",
        "themes",
        "icons",
        "formatter",
        "printer",
    ):
        source = subprocess.check_output(
            ["git", "show", f"{ref}:tree_printer/{name}.py"], encoding="utf-8"
        )
        child = types.ModuleType(f"{package}.{name}")
        child.__package__ = package
        sys.modules[child.__name__] = child
        exec(compile(source, f"{ref}/{name}.py", "exec"), child.__dict__)  # noqa: S102
    return sys.modules[f"{package}.printer"].TreePrinter, sys.modules[
        f"{package}.formatter"
    ].TreeFormatter


def measure(render, repeats):
    first, total = [], []
    for _ in range(repeats):
        start = time.perf_counter()
        lines = render()
        next(lines, None)
        first.append(time.perf_counter() - start)
        for _ in lines:
            pass
        total.append(time.perf_counter() - start)
    tracemalloc.start()
    for _ in render():
        pass
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {
        "first_seconds": statistics.median(first),
        "seconds": statistics.median(total),
        "peak_bytes": peak,
        "total_samples": total,
        "first_samples": first,
    }


def plot(rows, destination):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colors = {"baseline": "#b65d35", "optimized": "#287c8e"}
    metrics = [
        ("seconds", "Total formatting time", "Seconds", 1),
        ("first_seconds", "Time to first line", "Seconds", 1),
        ("peak_bytes", "Peak Python allocations", "KiB", 1024),
    ]
    with plt.rc_context(
        {"axes.spines.top": False, "axes.spines.right": False, "font.size": 10}
    ):
        for metric, title, unit, scale in metrics:
            fig, axes = plt.subplots(
                1, 3, figsize=(11, 3.8), layout="constrained", sharey=True
            )
            for ax, shape in zip(axes, ("flat", "deep", "balanced")):
                for version, color in colors.items():
                    selected = sorted(
                        (
                            r
                            for r in rows
                            if r["shape"] == shape and r["version"] == version
                        ),
                        key=lambda r: r["files"],
                    )
                    ax.plot(
                        [r["files"] for r in selected],
                        [r[metric] / scale for r in selected],
                        color=color,
                        marker="o",
                        label=version,
                    )
                ax.set(title=shape.capitalize(), xlabel="Files", ylabel=unit)
                ax.grid(axis="y", color="#dce3e7")
                ax.set_axisbelow(True)
            if metric == "first_seconds":
                for ax in axes:
                    ax.set_yscale("log")
                    ax.set_ylabel(f"{unit} (log scale)")
            else:
                axes[0].set_ylim(bottom=0)
            fig.suptitle(title)
            fig.legend(
                *axes[0].get_legend_handles_labels(),
                loc="outside lower center",
                ncol=2,
                frameon=False,
            )
            for extension in ("png", "svg"):
                fig.savefig(
                    destination / f"release-{metric}.{extension}",
                    dpi=180,
                    bbox_inches="tight",
                )
            plt.close(fig)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", default="v0.4.1")
    parser.add_argument("--sizes", nargs="+", type=int, default=[100, 1000, 3000])
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument(
        "--output", type=Path, default=Path("benchmark-results/release-comparison.json")
    )
    parser.add_argument("--figures", type=Path, default=Path("documents/figures"))
    args = parser.parse_args()
    if min(args.sizes) < 1 or args.repeats < 1:
        parser.error("sizes and repeats must be positive")
    BaselinePrinter, BaselineFormatter = load_baseline(args.baseline)
    rows = []
    with tempfile.TemporaryDirectory() as temporary:
        for shape in ("flat", "deep", "balanced"):
            for count in dict.fromkeys(args.sizes):
                root = Path(temporary) / f"{shape}-{count}"
                root.mkdir()
                make_workload(root, count, shape, 0)
                old, new = (
                    BaselinePrinter(root, show_size=True),
                    ScandirPrinter(root, show_size=True),
                )
                old_fmt, new_fmt = BaselineFormatter(), TreeFormatter()

                def baseline(old_fmt=old_fmt, old=old):
                    return iter(old_fmt.format(old.build_tree()))

                def optimized(new_fmt=new_fmt, new=new):
                    return new_fmt.iter_format(new.iter_entries())

                if [line.plain for line in baseline()] != [
                    line.plain for line in optimized()
                ]:
                    raise AssertionError(f"Output differs for {shape}, {count} files")
                for version, render in (
                    ("baseline", baseline),
                    ("optimized", optimized),
                ):
                    row = {
                        "shape": shape,
                        "files": count,
                        "version": version,
                        **measure(render, args.repeats),
                    }
                    rows.append(row)
                    print(shape, count, version, f"{row['seconds']:.4f}s", flush=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.figures.mkdir(parents=True, exist_ok=True)
    current = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], encoding="utf-8"
    ).strip()
    args.output.write_text(
        json.dumps(
            {"baseline": args.baseline, "current": current, "results": rows}, indent=2
        ),
        encoding="utf-8",
    )
    plot(rows, args.figures)


if __name__ == "__main__":
    main()
