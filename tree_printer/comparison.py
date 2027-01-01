"""Compare a JSON tree snapshot with a current tree."""

import json


def flatten(node, prefix=""):
    result = {}
    if not isinstance(node, dict) or not isinstance(node.get("children"), list):
        raise ValueError("invalid tree snapshot")
    for child in node["children"]:
        if not isinstance(child, dict) or not isinstance(child.get("name"), str):
            raise ValueError("invalid tree entry")
        path = f"{prefix}/{child['name']}" if prefix else child["name"]
        result[path] = (child.get("is_dir"), child.get("size"), child.get("modified"))
        result.update(flatten(child, path))
    return result


def compare_snapshot(snapshot_path, current):
    old = flatten(json.loads(snapshot_path.read_text(encoding="utf-8")))
    from dataclasses import asdict

    new = flatten(asdict(current))
    return {
        "added": sorted(new.keys() - old.keys()),
        "removed": sorted(old.keys() - new.keys()),
        "changed": sorted(path for path in old.keys() & new.keys()
                          if any(a is not None and a != b for a, b in zip(old[path], new[path]))),
    }
