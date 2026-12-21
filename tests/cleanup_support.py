"""Run the portable helper only against isolated fixtures."""

import json
import os
import subprocess
import sys
from pathlib import Path

from tests.automation_test_support import git, make_repo, sanitized_git_env

ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / "src/codexspec/cleanup_runtime.py"
FEATURE = "2026-1214-0053ab-feature"
OTHER = "2026-1214-0053bc-other"


def project_path(tmp_path, monkeypatch):
    tmp_path = tmp_path.resolve()
    for key in ("XDG_CACHE_HOME", "LOCALAPPDATA"):
        monkeypatch.setenv(key, str(tmp_path / "cache"))
    return tmp_path / "project with spaces"


def setup_repo(tmp_path, monkeypatch):
    return make_repo(project_path(tmp_path, monkeypatch))


def pristine_repos(tmp_path_factory, isolated_git_config, *, parent=None, prepare=None):
    """Give each test its own index, object store, working tree and cache."""
    from tests.cleanup_git_seed import seed_factory

    def build(root, patch):
        project = setup_repo(root, patch)
        if prepare is not None:
            prepare(project)

    initial = seed_factory(tmp_path_factory, isolated_git_config, build, parent=parent)

    def restore(tmp_path, monkeypatch):
        project = project_path(tmp_path, monkeypatch)
        seed, _ = initial()
        seed.restore(project.parent)
        return project

    return restore


def invoke(repo, operation, data=None, *, error=None, helper=HELPER, env=None):
    result = subprocess.run(
        [sys.executable, "-I", "-S", str(helper), operation],
        cwd=repo,
        input=json.dumps(data or {}).encode(),
        capture_output=True,
        env=sanitized_git_env() if env is None else env,
    )
    assert result.stdout, result.stderr
    value = json.loads(result.stdout)
    if error:
        assert result.returncode and value["status"] == "blocked" and error in value["error"], value
    else:
        assert result.returncode == 0, value
    return value


def _record_workspace(repo, feature, path, tip):
    entry = repo / ".git/codexspec-workspaces" / (feature + ".json")
    entry.parent.mkdir(exist_ok=True)
    data = {
        "workspace": str(path),
        "branch": feature,
        "baselines": [tip],
        "status": "ready",
        "warnings": [],
    }
    entry.write_text(json.dumps(data), encoding="utf-8")
    return entry


def workspace(repo, feature=FEATURE):
    path = Path(str(repo) + "-codexspec-worktrees") / feature
    git(repo, "worktree", "add", "-b", feature, str(path))
    tip = git(repo, "rev-parse", "HEAD").stdout.strip()
    return path, _record_workspace(repo, feature, path, tip)


def inactive_workspaces(repo, names, *, retired):
    """Prepare records for already removed checkouts without populating each tree."""
    tip = git(repo, "rev-parse", "HEAD").stdout.strip()
    commands = "".join(f"create refs/heads/{name} {tip}\n" for name in names)
    subprocess.run(
        ["git", "-C", str(repo), "update-ref", "-m", "branch: Created from HEAD", "--stdin"],
        input=commands.encode(),
        check=True,
        capture_output=True,
        env=sanitized_git_env(),
    )
    if retired:
        # Go through Git so the ref storage matches a real branch retirement.
        git(repo, "branch", "-d", "--", *retired)
    parent = Path(str(repo) + "-codexspec-worktrees")
    parent.mkdir(exist_ok=True)
    for name in names:
        _record_workspace(repo, name, parent / name, tip)


def rewrite_gitfile(marker: Path, pointer: str) -> None:
    # Git for Windows hides .git. Update the existing file without opening
    # it in create mode, which Windows refuses for hidden files.
    with marker.open("r+b") as stream:
        stream.write(pointer.encode("utf-8"))
        stream.truncate()


def link(source, target):
    import pytest

    try:
        target.symlink_to(source, target_is_directory=source.is_dir())
    except OSError as exc:
        if os.name != "nt":
            raise
        pytest.skip(f"symlinks unavailable: {exc}")


def inspect(repo, scope="cache", feature=None):
    request = {"scope": scope}
    if feature:
        request["feature"] = feature
    response = invoke(repo, "inspect", request)
    if scope != "all":
        assert ("branches" if scope == "cache" else "cache") not in response
    return response[scope] if scope != "all" else response


def approval(item, **extra):
    return {
        "id": item["id"],
        "operation": item["operation"],
        "snapshot": item["snapshot"],
        "authorized": True,
        "dependencies_clear": True,
        **extra,
    }
