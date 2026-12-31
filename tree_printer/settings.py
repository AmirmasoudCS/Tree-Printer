"""Load optional project settings from JSON."""

import json
from pathlib import Path

SETTING_TYPES = {
    "theme": str,
    "sort": str,
    "max_depth": int,
    "show_hidden": bool,
    "dirs_only": bool,
    "size": bool,
    "modified": bool,
    "icons": bool,
    "no_color": bool,
    "gitignore": bool,
    "ignore": list,
    "exclude_dirs": list,
    "exclude_files": list,
    "exclude_suffixes": list,
}


def load_settings(path: Path) -> dict:
    """Read and validate a project settings file."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("configuration must be a JSON object")
    for key, value in data.items():
        if key not in SETTING_TYPES or type(value) is not SETTING_TYPES[key]:
            raise ValueError(f"invalid setting: {key}")
        if isinstance(value, list) and not all(isinstance(item, str) for item in value):
            raise ValueError(f"{key} must contain strings")
    return data
