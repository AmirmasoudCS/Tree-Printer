"""Deterministic filesystem shapes and publication-ready PNG plots."""

from pathlib import Path


def make_workload(root: Path, count: int, shape: str, file_bytes: int) -> None:
    """Create count files with a fixed logical size in the requested shape."""
    for index in range(count):
        if shape == "flat":
            directory = root
        elif shape == "deep":
            directory = root.joinpath(*(["level"] * (index % 24 + 1)))
        elif shape == "balanced":
            directory = root / f"group_{index // 1000:04d}" / f"sub_{index // 100 % 10:02d}"
        else:
            raise ValueError(f"unknown shape {shape}")
        directory.mkdir(parents=True, exist_ok=True)
        with (directory / f"file_{index:07d}.dat").open("wb") as file:
            file.truncate(file_bytes)


def plot_workloads(rows, destination: Path) -> None:
    """Render timing and allocation panels using a light scientific style."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colors = {"flat": "#287c8e", "deep": "#8064a2", "balanced": "#c26b38"}
    markers = {"flat": "o", "deep": "s", "balanced": "^"}
    with plt.rc_context({"font.size": 10, "axes.spines.top": False,
                         "axes.spines.right": False, "savefig.facecolor": "white"}):
        fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
        for shape, color in colors.items():
            for index, size in enumerate(sorted({r["file_bytes"] for r in rows})):
                style = ["-", "--", ":", "-."][index % 4]
                selected = sorted((r for r in rows if r["shape"] == shape and r["file_bytes"] == size),
                                  key=lambda r: r["files"])
                if not selected:
                    continue
                x = [r["files"] for r in selected]
                label = f"{shape}, {size} B"
                for ax, metric, scale in [(axes[0], "seconds", 1), (axes[1], "peak_bytes", 1024)]:
                    ax.plot(x, [r[metric] / scale for r in selected], color=color,
                            marker=markers[shape], linestyle=style, label=label, linewidth=1.6)
        for ax, title, unit in zip(axes, ["(a) Construction time", "(b) Peak allocations"], ["Seconds", "KiB"]):
            ax.set(title=title, xlabel="Number of files", ylabel=unit)
            ax.grid(axis="y", color="#dce3e7", linewidth=0.8)
            ax.set_axisbelow(True)
            ax.set_ylim(bottom=0)
        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="outside lower center", ncol=3, frameon=False)
        fig.savefig(destination / "workloads.png", dpi=180, bbox_inches="tight")
        plt.close(fig)
        for metric, unit, title, filename in [
            ("seconds", "Seconds", "Construction time", "workload-timings.png"),
            ("peak_bytes", "KiB", "Peak Python allocations", "workload-memory.png"),
        ]:
            fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
            for shape, color in colors.items():
                for index, size in enumerate(sorted({r["file_bytes"] for r in rows})):
                    selected = sorted((r for r in rows if r["shape"] == shape and r["file_bytes"] == size),
                                      key=lambda r: r["files"])
                    if selected:
                        scale = 1024 if metric == "peak_bytes" else 1
                        ax.plot([r["files"] for r in selected], [r[metric] / scale for r in selected],
                                color=color, marker=markers[shape], linestyle=["-", "--", ":", "-."][index % 4],
                                label=f"{shape}, {size} B")
            ax.set(title=title, xlabel="Number of files", ylabel=unit, ylim=(0, None))
            ax.grid(axis="y", color="#dce3e7")
            ax.set_axisbelow(True)
            ax.legend(frameon=False, fontsize=8, ncol=2)
            fig.savefig(destination / filename, dpi=180, bbox_inches="tight")
            plt.close(fig)
