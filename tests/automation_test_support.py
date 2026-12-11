"""Shared deterministic Git fixtures for automation tests."""

from __future__ import annotations

import os
import shutil
import subprocess
from collections import OrderedDict
from pathlib import Path

_FALLBACK_GIT_LOCAL_ENV_VARS = {
    "GIT_CONFIG",
    "GIT_CONFIG_PARAMETERS",
    "GIT_CONFIG_COUNT",
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_IMPLICIT_WORK_TREE",
    "GIT_INDEX_FILE",
    "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES",
    "GIT_COMMON_DIR",
    "GIT_GRAFT_FILE",
    "GIT_NO_REPLACE_OBJECTS",
    "GIT_REPLACE_REF_BASE",
    "GIT_PREFIX",
    "GIT_INTERNAL_SUPER_PREFIX",
    "GIT_SHALLOW_FILE",
}


# Names are a property of the selected native Git binary, not repository state.
# Never cache environment values, command results or an unknown/script launcher.
_GIT_EXECUTION_SELECTORS = ("PATH", "GIT_EXEC_PATH", "DEVELOPER_DIR")
_GIT_LOCAL_ENV_CACHE: OrderedDict[tuple, frozenset[str]] = OrderedDict()


def _git_catalogue_key() -> tuple | None:
    executable = shutil.which("git")
    if executable is None:
        return None
    try:
        path = Path(executable).resolve(strict=True)
        with path.open("rb") as stream:
            signature = stream.read(4)
        if not (
            signature.startswith(b"MZ")
            or signature
            in {
                b"\x7fELF",
                b"\xfe\xed\xfa\xce",
                b"\xce\xfa\xed\xfe",
                b"\xfe\xed\xfa\xcf",
                b"\xcf\xfa\xed\xfe",
                b"\xca\xfe\xba\xbe",
                b"\xbe\xba\xfe\xca",
            }
        ):
            return None
        stat = path.stat()
        return (
            str(path),
            stat.st_dev,
            stat.st_ino,
            stat.st_size,
            stat.st_mtime_ns,
            stat.st_ctime_ns,
            tuple(os.environ.get(name) for name in _GIT_EXECUTION_SELECTORS),
        )
    except OSError:
        return None


def _git_local_environment_variables() -> frozenset[str]:
    key = _git_catalogue_key()
    if key is not None and key in _GIT_LOCAL_ENV_CACHE:
        _GIT_LOCAL_ENV_CACHE.move_to_end(key)
        return _GIT_LOCAL_ENV_CACHE[key]
    discovery_environment = os.environ.copy()
    for name in _FALLBACK_GIT_LOCAL_ENV_VARS:
        discovery_environment.pop(name, None)
    result = subprocess.run(
        [key[0] if key is not None else "git", "rev-parse", "--local-env-vars"],
        check=False,
        capture_output=True,
        encoding="utf-8",
        env=discovery_environment,
    )
    reported = set(result.stdout.split()) if result.returncode == 0 else set()
    names = frozenset(_FALLBACK_GIT_LOCAL_ENV_VARS | reported)
    if key is not None and result.returncode == 0 and _git_catalogue_key() == key:
        _GIT_LOCAL_ENV_CACHE[key] = names
        if len(_GIT_LOCAL_ENV_CACHE) > 16:
            _GIT_LOCAL_ENV_CACHE.popitem(last=False)
    return names


def sanitized_git_env() -> dict[str, str]:
    """Caller-local Git variables break nested repositories (see P-2026-0829-0035hy-1)."""
    env = os.environ.copy()
    for name in _git_local_environment_variables():
        env.pop(name, None)
    return env


def git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        check=check,
        capture_output=True,
        encoding="utf-8",
        env=sanitized_git_env(),
    )


def make_repo(path: Path) -> Path:
    path.mkdir()
    # Route setup through the sanitized env too: under `git commit` the hook
    # environment exports GIT_INDEX_FILE etc. that would poison nested repos.
    subprocess.run(
        ["git", "init", "-b", "main", str(path)],
        check=True,
        capture_output=True,
        env=sanitized_git_env(),
    )
    git(path, "config", "user.name", "CodexSpec Tests")
    git(path, "config", "user.email", "tests@codexspec.invalid")
    (path / "README.md").write_text("initial\n")
    git(path, "add", "README.md")
    git(path, "commit", "-m", "chore: initial")
    return path


def make_bare_remote(path: Path, source: Path) -> Path:
    subprocess.run(
        ["git", "clone", "--bare", str(source), str(path)],
        check=True,
        capture_output=True,
        env=sanitized_git_env(),
    )
    # Cloning does not copy source-local config; attached worktrees commit here too.
    git(path, "config", "user.name", "CodexSpec Tests")
    git(path, "config", "user.email", "tests@codexspec.invalid")
    git(source, "remote", "add", "origin", str(path))
    git(source, "fetch", "origin")
    git(source, "remote", "set-head", "origin", "main")
    return path
