# Compare tree snapshots

Save a snapshot outside the project directory, then compare it after making changes.

```bash
tp project --format json --size --modified --output snapshot.json
tp project --compare snapshot.json
tp project --compare snapshot.json --format json
```

The comparison lists added, removed and changed relative paths. Changes include file type and any size or modification timestamps recorded in the snapshot. Directory timestamp changes can also appear. Use the same filters and depth for both commands to keep comparisons consistent.
