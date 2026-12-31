# Benchmarks

Install the benchmark dependencies with `python -m pip install -e ".[benchmark]"`, then run from the repository root.

```bash
python -m benchmarks.run
python -m benchmarks.run --sizes 1000 10000 --repeats 5 --output benchmark-results
python -m benchmarks.run --shapes deep balanced --file-bytes 0 4096 --sizes 100 1000
```

The benchmark creates temporary directories, measures tree construction with size metadata enabled, and removes the fixture afterward. Fixture creation is excluded from timings. The median uses uninstrumented runs. A separate run measures peak Python allocations with `tracemalloc` and captures cumulative function timings with `cProfile`.

The flat workload places files at the root, deep uses a chain of up to 24 directories, and balanced distributes files across two directory levels. `--file-bytes` controls logical file size. Traversal reads metadata rather than file contents, so size alone should have little effect on runtime.

`benchmark-results/report.json` contains samples, peak allocation bytes, platform information, and the most expensive functions. The local command also writes `documents/figures/timings.svg` and `documents/figures/memory.svg`. Use `--figures-dir PATH` to change their location. GitHub Actions uploads the report and figures as an artifact on each push and manual run.

## Example results

![Timing and memory across workloads](figures/workloads.png)

Download individual PNG figures for [timing](figures/workload-timings.png) and [memory](figures/workload-memory.png).

These light-background figures are a snapshot from a local benchmark run. The timing points show medians, and whiskers show the minimum and maximum measured runs. The memory figure shows peak traced Python allocations. Results vary by machine.

![Median tree construction time](figures/timings.svg)

![Peak Python allocations](figures/memory.svg)

Compare runs on the same machine and Python version. Filesystem caches, runner load, and operating systems affect results. Profile times include profiler overhead and cumulative times overlap. Peak allocations exclude native and operating-system memory.
