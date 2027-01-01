# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/).

---

## [0.6.0] - 2027-01-01

### Added
- Added an interactive browser (`--browse`), directory statistics (`--stats`), JSON snapshot comparison (`--compare`) and Git status reports (`--git-status`).
- Added streaming text output to reduce time to first output and avoid retaining the full tree.

### Performance comparison

The following local Windows measurements compare the original `v0.4.1`
tree builder with the optimized streaming implementation. At 3,000 files,
total formatting was approximately 40× faster for flat trees, 21× for deep
trees and 26× for balanced trees. Results vary by filesystem and machine.
The benchmark verified equivalent plain-text output before timing.

**Total formatting time**

![Total formatting time comparison](documents/figures/release-seconds.png)

**Time to first formatted line**

![Time to first line comparison on a logarithmic scale](documents/figures/release-first_seconds.png)

**Peak Python allocations**

![Peak Python allocation comparison](documents/figures/release-peak_bytes.png)

See the [benchmark guide](documents/benchmarks.md#release-comparison) for
methodology and [raw measurements](documents/figures/release-comparison.json).

---

## [0.5.0] - 2027-01-01

### Added
- Added `--ignore` patterns, reusable `.tree-printer.json` settings, and JSON output with `--format json`.
- Added benchmark workloads, timing and memory figures, and automated benchmark artifacts.
- Added detailed guides for configuration, CLI usage, and development.

### Changed
- Switched CLI traversal to `os.scandir()` and reused directory nodes to reduce filesystem work.
- Limited traversal by display depth and reduced redundant file type checks.
- Expanded cross-platform CI and added Ruff checks.

### Fixed
- Handled inaccessible directories and broken links more gracefully, and avoided following directory symlink cycles.
- Used fresh timestamps for modified-date sorting and metadata on Windows.

---

## [0.3.0] - 2026-05-13

### Added
- Initial public release of **Tree Printer**
- Directory tree generation from the command line
- Optional file and directory icons (`--icons`)
- Sorting support (`--sort name | size | modified`)
- File metadata display (size and modified time)
- File and directory exclusion options

### Changed
- Designed a modular architecture consisting of `printer`, `formatter`, `icons`, and `cli` modules
- Improved CLI help and overall user experience
- Created a clean and extensible formatter design

### Documentation
- Added a comprehensive README
- Added usage examples
- Added a complete CLI options reference
- Added preview output examples

---

## [0.3.1] - 2026-05-14

### Added
- Added the `--version` (`-v`) command to display the current Tree Printer version

### Changed
- Improved package metadata
- Improved installation behavior

---

## [0.4.0] - 2026-07-03

### Added
- Comprehensive test suite using **pytest**
- Automated Continuous Integration (CI) using **GitHub Actions**
- Automated testing across supported Python versions
- Improved project metadata for PyPI
- Added project URLs, keywords, and classifiers to package metadata

### Changed
- Modernized packaging configuration
- Improved development workflow
- Enhanced project documentation
- Updated the project to follow modern Python packaging best practices
