"""Restore private copies of known, pristine Git test fixtures."""

import os
import stat
from collections import Counter
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest


@dataclass(frozen=True)
class GitSeed:
    """Immutable contents of one throwaway fixture, never a live repository."""

    parent: Path
    directories: tuple[Path, ...]
    files: tuple[tuple[Path, int, tuple[bytes, ...]], ...]
    links: tuple[tuple[Path, Path], ...]
    hidden: tuple[Path, ...]

    @classmethod
    def capture(cls, root: Path) -> "GitSeed":
        # pytest creates all copies under the same worker directory. Change only
        # its child name, which is identical in Git, native and JSON path syntax.
        token = root.name.encode("ascii")
        assert root == root.resolve() and root.name not in str(root.parent)
        directories, files, links, hidden = [], [], [], []
        seen, expected, counts = {}, {}, Counter()
        for path in sorted(root.rglob("*")):
            info = path.lstat()
            name = path.relative_to(root)
            if os.name == "nt":
                assert not info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
                if info.st_file_attributes & stat.FILE_ATTRIBUTE_HIDDEN:
                    hidden.append(name)
            if stat.S_ISDIR(info.st_mode):
                directories.append(name)
                continue
            assert stat.S_ISREG(info.st_mode) and path.name not in {"alternates", "shallow"}
            assert not path.name.endswith(".lock")
            if info.st_nlink > 1:
                # A local bare clone can share objects with its own source only.
                assert "objects" in name.parts
                key = info.st_dev, info.st_ino
                counts[key] += 1
                expected[key] = info.st_nlink
                if key in seen:
                    links.append((name, seen[key]))
                    continue
                seen[key] = name
            data = path.read_bytes()
            parts = data.split(token)
            if len(parts) > 1:
                assert b"\0" not in data and "objects" not in name.parts
                assert (
                    path.name in {".git", "config", "FETCH_HEAD", "gitdir"}
                    or "logs" in name.parts
                    or "codexspec-workspaces" in name.parts
                ), name
            files.append((name, stat.S_IMODE(info.st_mode), tuple(parts)))
        assert counts == expected
        return cls(root.parent, tuple(directories), tuple(files), tuple(links), tuple(hidden))

    def restore(self, root: Path) -> None:
        assert root == root.resolve() and root.parent == self.parent and not any(root.iterdir())
        replacement = root.name.encode("ascii")
        for directory in self.directories:
            (root / directory).mkdir()
        for name, mode, parts in self.files:
            path = root / name
            with path.open("xb") as stream:
                stream.write(replacement.join(parts))
            path.chmod(mode)
        for name, existing in self.links:
            os.link(root / existing, root / name)
        if self.hidden:
            # Git for Windows hides .git files and directories. chmod alone
            # would make a rewritten gitfile behave differently from a real one.
            import ctypes

            for name in self.hidden:
                path = root / name
                flags = path.stat().st_file_attributes & ~stat.FILE_ATTRIBUTE_NORMAL
                if not ctypes.windll.kernel32.SetFileAttributesW(str(path), flags | stat.FILE_ATTRIBUTE_HIDDEN):
                    raise ctypes.WinError()


def seed_factory(tmp_path_factory, isolated_git_config, build, *, parent=None):
    """Prepare a known layout once per worker, after per-test Git isolation."""
    parent = parent or tmp_path_factory.getbasetemp()
    # Finish automatic maintenance before taking a snapshot. Keep these
    # settings outside the fixture so restored repositories use normal Git.
    config = tmp_path_factory.mktemp("seed-config") / "config"
    config.write_bytes(
        isolated_git_config.read_bytes() + b"\n[maintenance]\n\tautoDetach = false\n[gc]\n\tautoDetach = false\n"
    )

    @cache
    def prepare(*args):
        with (
            TemporaryDirectory(dir=parent, prefix="git-seed-") as directory,
            pytest.MonkeyPatch.context() as patch,
        ):
            root = Path(directory).resolve()
            patch.setenv("GIT_CONFIG_GLOBAL", str(config))
            # Return only portable values such as object IDs, never live paths.
            details = build(root, patch, *args)
            return GitSeed.capture(root), details

    return prepare
