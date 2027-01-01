# Directory statistics

Run `tp . --stats` to summarize the selected tree. Counts include visible descendants and exclude the root directory. Filters and depth limits apply.

Use `tp . --stats --format json` for a machine-readable summary. Add `--output stats.json` to save it. The summary includes file and directory counts, total file bytes and counts by extension. Files without an extension appear under `(none)`.
