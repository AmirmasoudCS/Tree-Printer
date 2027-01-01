# Git status summaries

Run `tp project --git-status` inside a Git working tree to list tracked, untracked and modified paths. Modified paths include staged changes and deletions. Tracked paths can also appear under modified.

Use `tp project --git-status --format json --output status.json` for a machine-readable report. Git must be installed and available on the command line. Git status uses Git's ignore rules and is independent of Tree Printer's display filters.
