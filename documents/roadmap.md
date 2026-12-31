# Project roadmap

The goal is a dependable, fast directory tree CLI for everyday projects and large repositories.

## 1. Bound traversal by depth

Make `--max-depth` stop directory traversal at the displayed boundary. This reduces filesystem work and avoids accessing deeper directories. This is the first priority because it improves an existing option without introducing new configuration.

## 2. Handle filesystem errors gracefully

Report inaccessible directories and broken links clearly while continuing with accessible entries. Define and test symlink handling, including cycles.

## 3. Add reusable configuration

Explore a project configuration file for themes, filters and sorting. Define precedence so explicit CLI options override configuration.

## 4. Expand export formats

Add structured JSON export for scripts and documentation tooling, keeping plain text as the default.

## 5. Improve release confidence

Test supported Python versions across operating systems, add formatting and lint checks, and document the release process.
