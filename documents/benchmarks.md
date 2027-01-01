# Benchmarks

## Traversal experiments

Run `python -m benchmarks.compare_backends --sizes 1000 3000 --repeats 3` to compare the original traversal with `os.scandir()`. The command checks tree equality and writes timing samples and peak allocations to `benchmark-results/backend-comparison.json`.

On a local Windows run, sequential `scandir` took 0.0067s versus 0.1904s for the original 1,000-file flat workload. The 1,000-file balanced workload took 0.0568s versus 0.7947s. Results depend on filesystem and cache state.

A four-worker prototype was also measured. At 3,000 files it improved the balanced case from 0.192s to 0.132s, but slowed the flat case from 0.081s to 3.276s and increased peak allocations. The threaded prototype was removed. Network filesystems may warrant a separate experiment.

Install the benchmark dependencies with `python -m pip install -e ".[benchmark]"`, then run from the repository root.

```bash
python -m benchmarks.run
python -m benchmarks.run --sizes 1000 10000 --repeats 5 --output benchmark-results
python -m benchmarks.run --shapes deep balanced --file-bytes 0 4096 --sizes 100 1000
```

The benchmark creates temporary directories, measures tree construction with size metadata enabled, and removes the fixture afterward. Fixture creation is excluded from timings. The median uses uninstrumented runs. A separate run measures peak Python allocations with `tracemalloc` and captures cumulative function timings with `cProfile`.

The flat workload places files at the root, deep uses a chain of up to 24 directories, and balanced distributes files across two directory levels. `--file-bytes` controls logical file size. Traversal reads metadata rather than file contents, so size alone should have little effect on runtime.

`benchmark-results/report.json` contains samples, peak allocation bytes, platform information, and the most expensive functions. The local command writes SVG and PNG figures to `documents/figures/`. Use `--figures-dir PATH` to change their location. GitHub Actions uploads the report and figures as an artifact on each push and manual run.

Run `python -m benchmarks.compare_streaming --files 3000` to compare time to first output and peak allocations for streaming and full-tree formatting. Use `python -m benchmarks.compare_scan_nodes --baseline REVISION` to compare directory-node reuse against an earlier Git revision.

## Release comparison

The following comparison uses the original path-based tree builder from
`v0.4.1` and the current streaming traversal. Both render the same generated
trees with file sizes enabled. The benchmark checks plain-text output equality
before measuring. The baseline tag must be available in the local Git history.

```bash
python -m benchmarks.compare_releases
python -m benchmarks.compare_releases --baseline v0.4.1 --sizes 100 1000 3000 --repeats 5
```

Install the benchmark extra first as described above. The command writes a JSON
report to `benchmark-results/release-comparison.json` and PNG and SVG figures
to `documents/figures/`. Use `--output` and `--figures` to change those paths.
The checked-in [measurement data](figures/release-comparison.json) records the
revision and individual timing samples.

At 3,000 files, total formatting was about 40× faster for flat trees, 21× for
deep trees and 26× for balanced trees in this local Windows run. These are
median elapsed times for consuming formatted lines without terminal output.
Time to first line includes building the entire tree for the baseline. Peak
memory is measured in a separate `tracemalloc` run and covers Python
allocations, excluding native and operating-system memory. Results depend on
filesystem caching, machine load and tree shape. File contents are empty, so
these measurements do not represent reading file contents.

![Total formatting time by tree shape and file count](figures/release-seconds.png)

![Time to first formatted line on a logarithmic scale](figures/release-first_seconds.png)

![Peak traced Python allocations by tree shape](figures/release-peak_bytes.png)

## Example results

![Timing and memory across workloads](figures/workloads.png)

Download individual PNG figures for [timing](figures/workload-timings.png) and [memory](figures/workload-memory.png).

These light-background figures are a snapshot from a local benchmark run. The timing points show medians, and whiskers show the minimum and maximum measured runs. The memory figure shows peak traced Python allocations. Results vary by machine.

![Median tree construction time](figures/timings.svg)

![Peak Python allocations](figures/memory.svg)

Compare runs on the same machine and Python version. Filesystem caches, runner load, and operating systems affect results. Profile times include profiler overhead and cumulative times overlap. Peak allocations exclude native and operating-system memory.
