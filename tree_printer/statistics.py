"""Summarize a built tree."""

from collections import Counter
from pathlib import Path


def tree_statistics(root):
    files = directories = total_bytes = 0
    extensions = Counter()
    pending = list(root.children)
    while pending:
        node = pending.pop()
        if node.is_dir:
            directories += 1
            pending.extend(node.children)
        else:
            files += 1
            total_bytes += node.size or 0
            extensions[Path(node.name).suffix.lower() or "(none)"] += 1
    return {"files": files, "directories": directories, "total_bytes": total_bytes,
            "extensions": dict(sorted(extensions.items()))}
