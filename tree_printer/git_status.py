"""Read Git file status for a project directory."""

import os
import subprocess


def git_file_status(root):
    def git(*args):
        result = subprocess.run(["git", "-C", str(root), *args], capture_output=True)
        if result.returncode:
            raise ValueError(os.fsdecode(result.stderr).strip() or "Git command failed")
        return result.stdout

    prefix = os.fsdecode(git("rev-parse", "--show-prefix")).strip()
    tracked = {os.fsdecode(p) for p in git("ls-files", "-z", "--cached").split(b"\0") if p}
    statuses = {}
    for record in git("status", "--porcelain=v1", "-z", "--no-renames", "--untracked-files=all", "--", ".").split(b"\0"):
        if not record:
            continue
        code, path = os.fsdecode(record[:2]), os.fsdecode(record[3:])
        if path.startswith(prefix):
            statuses[path[len(prefix):]] = "untracked" if code == "??" else "modified"
    return {"tracked": sorted(tracked), "untracked": sorted(p for p, s in statuses.items() if s == "untracked"),
            "modified": sorted(p for p, s in statuses.items() if s == "modified")}
