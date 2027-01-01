"""Directory traversal using cached directory-entry metadata."""

import os
import sys

from .models import TreeNode
from .printer import TreePrinter


class ScandirPrinter(TreePrinter):
    def build_tree(self, path=None, max_depth=None, depth=0):
        path = path or self.root
        size = modified = None
        is_dir = path.is_dir()
        try:
            if path.is_symlink() and not path.exists():
                print(f"Warning: broken link {path}", file=sys.stderr)
            if self.show_size or self.show_modified:
                metadata = path.stat()
                if self.show_size and path.is_file():
                    size = metadata.st_size
                if self.show_modified:
                    modified = metadata.st_mtime
        except OSError as error:
            print(f"Warning: cannot inspect {path}: {error}", file=sys.stderr)
        node = TreeNode(path.name, is_dir, size, modified)
        if is_dir and (not depth or not path.is_symlink()):
            self._scan_children(path, node, max_depth, depth)
        return node

    def _scan_children(self, path, node, max_depth, depth):
        if max_depth is not None and depth > max_depth:
            return
        for _, child, child_node, symlink in self._read_entries(path):
            if child_node.is_dir and not symlink:
                self._scan_children(child, child_node, max_depth, depth + 1)
            node.children.append(child_node)

    def _read_entries(self, path):
        entries = []
        try:
            with os.scandir(path) as iterator:
                for entry in iterator:
                    child = path / entry.name
                    try:
                        directory = entry.is_dir()
                        if not self.show_hidden and entry.name.startswith("."):
                            continue
                        if directory and entry.name in self.exclude_dirs:
                            continue
                        if not directory and (
                            entry.name in self.exclude_files or child.suffix in self.exclude_suffixes
                        ) and entry.is_file():
                            continue
                        if self.matches_ignore_pattern(child) or (self.dirs_only and not directory):
                            continue
                        if self.gitignore_spec is not None:
                            relative = child.relative_to(self.root).as_posix() + ("/" if directory else "")
                            if self.gitignore_spec.match_file(relative):
                                continue
                        metadata = None
                        if self.show_size or self.show_modified or self.sort_by != "name":
                            try:
                                # Windows directory entries can expose cached timestamps
                                # that differ from a fresh path stat.
                                metadata = child.stat() if self.show_modified or self.sort_by == "modified" else entry.stat()
                            except OSError as error:
                                print(f"Warning: cannot inspect {child}: {error}", file=sys.stderr)
                        if entry.is_symlink() and not child.exists():
                            print(f"Warning: broken link {child}", file=sys.stderr)
                        child_node = TreeNode(entry.name, directory)
                        if metadata is not None:
                            if self.show_size and entry.is_file():
                                child_node.size = metadata.st_size
                            if self.show_modified:
                                child_node.modified = metadata.st_mtime
                        value = 0
                        if metadata is not None and self.sort_by == "size":
                            value = -metadata.st_size
                        elif metadata is not None and self.sort_by == "modified":
                            value = -metadata.st_mtime
                        entries.append(((not directory, value, entry.name.lower()), child, child_node, entry.is_symlink()))
                    except OSError as error:
                        print(f"Warning: cannot inspect {child}: {error}", file=sys.stderr)
        except OSError as error:
            print(f"Warning: cannot read {path}: {error}", file=sys.stderr)
            return []
        return sorted(entries, key=lambda item: item[0])

    def iter_entries(self, max_depth=None):
        """Yield nodes with their drawing prefix and last-sibling flag."""
        if max_depth is not None and max_depth < 0:
            return
        root = self.build_tree(max_depth=-1)
        yield root, None, True

        def walk(path, prefix, depth):
            if max_depth is not None and depth > max_depth:
                return
            entries = self._read_entries(path)
            for index, (_, child, node, symlink) in enumerate(entries):
                last = index == len(entries) - 1
                yield node, prefix, last
                if node.is_dir and not symlink:
                    yield from walk(child, prefix + ("    " if last else "│   "), depth + 1)

        if root.is_dir:
            yield from walk(self.root, "", 0)
