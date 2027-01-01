import subprocess

from tree_printer.git_status import git_file_status


def test_git_status_groups_paths(tmp_path, monkeypatch):
    def run(command, **kwargs):
        args = command[3:]
        data = {
            ("rev-parse", "--show-prefix"): b"sub/\n",
            ("ls-files", "-z", "--cached"): b"main.py\0",
            ("status", "--porcelain=v1", "-z", "--no-renames", "--untracked-files=all", "--", "."):
                b" M sub/main.py\0?? sub/new.py\0",
        }[tuple(args)]
        return subprocess.CompletedProcess(command, 0, data, b"")

    monkeypatch.setattr(subprocess, "run", run)
    assert git_file_status(tmp_path) == {
        "tracked": ["main.py"], "untracked": ["new.py"], "modified": ["main.py"]
    }
