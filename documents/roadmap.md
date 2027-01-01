# Project roadmap

The goal is a dependable, fast directory tree CLI for everyday projects and large repositories. Check off items as they are completed.

## Priorities

- [x] **Bound traversal by depth**
  - Stop scanning beyond the displayed `--max-depth` boundary.
  - Add regression tests for bounded and unlimited traversal.
- [x] **Handle filesystem errors gracefully**
  - Report inaccessible directories and broken links while continuing with accessible entries.
  - Define and test symlink handling, including cycles.
- [x] **Add reusable configuration**
  - Support project settings for themes, filters and sorting.
  - Let explicit CLI options override configuration.
- [x] **Expand export formats**
  - Add structured JSON export for scripts and documentation tooling.
  - Keep plain text as the default.
- [x] **Improve release confidence**
  - Test supported Python versions across operating systems.
  - Add formatting and lint checks and document the release process.

## Next phases

- [x] **Phase 1: Streaming text output**
  - Emit tree lines as directories are traversed to reduce memory usage and time to first output.
  - Preserve text formatting, filtering, sorting and depth limits. Keep JSON export compatible.
  - Benchmark memory and time against the existing renderer.
- [x] **Phase 2: Interactive terminal browser**
  - Explore expanding and collapsing directories with keyboard navigation.
  - Keep the existing command-line output available.
- [x] **Phase 3: Directory statistics**
  - Show file counts, total size and extension counts for a selected tree.
- [x] **Phase 4: Tree comparison**
  - Compare JSON snapshots and report added, removed and changed entries.
- [x] **Phase 5: Git integration**
  - Optionally display tracked, untracked and modified status in repositories.
- [ ] **Optional native backend**
  - Evaluate C or Rust only if profiling shows a meaningful remaining bottleneck.

The five feature phases are complete. A native backend remains conditional on profiling results.
