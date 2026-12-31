from pathlib import Path
from fnmatch import fnmatchcase
import sys
import stat
import pathspec
from .config import DEFAULT_EXCLUDE_DIRS 
from .config import DEFAULT_EXCLUDE_FILES 
from .config import DEFAULT_EXCLUDE_SUFFIXES 
from .models import TreeNode
from .formatter import TreeFormatter
from rich.console import Console
class TreePrinter:
    def __init__(
        self,
        root_path : str | Path = ".",
        exclude_dirs : list[str] | None = None,
        exclude_files : list[str] | None = None,
        exclude_suffixes : list[str] | None = None,
        show_hidden : bool = False,
        dirs_only : bool = False,
        show_size : bool = False,
        show_modified : bool = False,
        sort_by : str = "name",
        use_gitignore : bool = False,
        ignore_patterns : list[str] | None = None,
        console: Console | None = None,
    ):
        self.root = Path(root_path)
        self.use_gitignore = use_gitignore
        self.ignore_patterns = ignore_patterns or []
        self.gitignore_spec = self.load_gitignore() if use_gitignore else None
        self.show_hidden = show_hidden
        self.dirs_only = dirs_only
        self.show_size = show_size
        self.show_modified = show_modified
        self.sort_by = sort_by 

        self.exclude_dirs = (DEFAULT_EXCLUDE_DIRS if exclude_dirs is None else exclude_dirs)
        self.exclude_files = (DEFAULT_EXCLUDE_FILES if exclude_files is None else exclude_files)
        self.exclude_suffixes = (DEFAULT_EXCLUDE_SUFFIXES if exclude_suffixes is None else exclude_suffixes)
        self.console = console or Console()
    def should_exclude(self, path: Path) -> bool:
        if path.name in self.exclude_dirs and path.is_dir():
            return True
        if (path.name in self.exclude_files or path.suffix in self.exclude_suffixes) and path.is_file():
            return True

        if self.matches_ignore_pattern(path):
            return True

        spec = getattr(self, "gitignore_spec", None)
        if spec is not None:
            try:
                rel = path.relative_to(self.root)
            except ValueError:
                return False
            rel_str = rel.as_posix()
            if path.is_dir():
                rel_str += "/"
            if spec.match_file(rel_str):
                return True
        return False

    def matches_ignore_pattern(self, path: Path) -> bool:
        """Return whether a path matches a user-provided ignore pattern."""
        if not self.ignore_patterns:
            return False
        try:
            relative = path.relative_to(self.root).as_posix()
        except ValueError:
            return False
        return any(
            fnmatchcase(path.name, pattern)
            or fnmatchcase(relative, pattern.rstrip("/"))
            for pattern in self.ignore_patterns
        )
    def load_gitignore(self) -> pathspec.PathSpec | None:
        gitignore_path = self.root/".gitignore"
        if not gitignore_path.exists():
            return None
        try:
            with open(gitignore_path, "r", encoding="utf-8") as f:
                return pathspec.PathSpec.from_lines("gitignore", f.readlines())  # was "gitwildmatch"
        except (OSError, UnicodeDecodeError):
            return None
        
    def render(
        self,
        show_icons: bool = False,
        theme_name: str = "default",
        max_depth: int | None = None,
        no_color: bool = False,
    ) -> None:
        root = self.build_tree(max_depth=max_depth)
        formatter = TreeFormatter(show_icons=show_icons, theme_name=theme_name)
        lines = formatter.format(root, max_depth=max_depth)
        for line in lines:
            self.console.print(line)
    def get_items(self, path: Path) -> list[Path]:
        try:
            return sorted(
            [
                item
                for item in path.iterdir()
                if (
                    (self.show_hidden or not item.name.startswith("."))
                    and not self.should_exclude(item)
                    and (not self.dirs_only or item.is_dir())
                )
            ],
                key=self.sort_key
            )
        except OSError as error:
            print(f"Warning: cannot read {path}: {error}", file=sys.stderr)
            return []

    def build_tree(
        self, path: Path | None = None, max_depth: int | None = None, depth: int = 0
    ) -> TreeNode:
        path = path or self.root
        size = None
        modified = None
        is_dir = None
        try:
            if path.is_symlink() and not path.exists():
                print(f"Warning: broken link {path}", file=sys.stderr)
            if self.show_size or self.show_modified:
                metadata = path.stat()
                is_dir = stat.S_ISDIR(metadata.st_mode)
                if self.show_size and stat.S_ISREG(metadata.st_mode):
                    size = metadata.st_size
                if self.show_modified:
                    modified = metadata.st_mtime
        except OSError as error:
            print(f"Warning: cannot inspect {path}: {error}", file=sys.stderr)
        if is_dir is None:
            is_dir = path.is_dir()
        node = TreeNode(
            name=path.name,
            is_dir=is_dir,
                size=size,
                modified=modified
        )

        if is_dir and (depth == 0 or not path.is_symlink()) and (max_depth is None or depth <= max_depth):
            for item in self.get_items(path):
                child_node = self.build_tree(item, max_depth=max_depth, depth=depth + 1)
                node.children.append(child_node)

        return node
    def sort_key(self, path : Path):
        if self.sort_by == "size":
            try:
                size = path.stat().st_size
            except OSError:
                size = 0
            return (not path.is_dir(), -size, path.name.lower())
        elif self.sort_by == "modified":
            try:
                mtime = path.stat().st_mtime
            except OSError:
                mtime = 0 
            return (not path.is_dir(), -mtime, path.name.lower())
        return (not path.is_dir(), path.name.lower())
