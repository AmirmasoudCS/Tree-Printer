# Project roadmap

The goal is a dependable, fast directory tree CLI for everyday projects and large repositories. Check off items as they are completed.

## Priorities

- [x] **Bound traversal by depth**
  - Stop scanning beyond the displayed `--max-depth` boundary.
  - Add regression tests for bounded and unlimited traversal.
- [ ] **Handle filesystem errors gracefully**
  - Report inaccessible directories and broken links while continuing with accessible entries.
  - Define and test symlink handling, including cycles.
- [ ] **Add reusable configuration**
  - Support project settings for themes, filters and sorting.
  - Let explicit CLI options override configuration.
- [ ] **Expand export formats**
  - Add structured JSON export for scripts and documentation tooling.
  - Keep plain text as the default.
- [ ] **Improve release confidence**
  - Test supported Python versions across operating systems.
  - Add formatting and lint checks and document the release process.

## Choosing the next item

The order above is a suggested priority. Select the next item before starting implementation.
