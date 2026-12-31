# Benchmarks

Install the checkout with `python -m pip install -e .`, then run from the repository root.

```bash
python -m benchmarks.run
python -m benchmarks.run --sizes 1000 10000 --repeats 5 --output benchmark-results
```

The benchmark creates temporary directories, measures tree construction with size metadata enabled, and removes the fixture afterward. Fixture creation is excluded from timings. The median uses uninstrumented runs. A separate run measures peak Python allocations with `tracemalloc` and captures cumulative function timings with `cProfile`.

`benchmark-results/report.json` contains samples, peak allocation bytes, platform information, and the most expensive functions. `timings.svg` charts median times and `memory.svg` charts peak Python allocations. GitHub Actions uploads these files as an artifact on each push and manual run.

Compare runs on the same machine and Python version. Filesystem caches, runner load, and operating systems affect results. Profile times include profiler overhead and cumulative times overlap. Peak allocations exclude native and operating-system memory.
