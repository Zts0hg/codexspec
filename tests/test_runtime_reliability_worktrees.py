"""New allocations and redirects through the default worktree helper."""

import os
import shutil
import stat
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from codexspec.automation import AutomationError
from codexspec.worktrees import WorkspaceManager
from tests.automation_test_support import git, make_repo

FEATURE = "2026-1203-0000aa-fixture"


@pytest.mark.parametrize("content", ["requirements.md", ".gitkeep", "empty"])
@pytest.mark.parametrize("location", ["checkout", "baseline"])
def test_new_worktree_rejects_allocated_feature_directory(tmp_path, content, location):
    repo = make_repo((tmp_path / "repo").resolve())
    feature = repo / ".codexspec/specs" / FEATURE
    feature.mkdir(parents=True)
    if content != "empty":
        (feature / content).write_text("user content\n", encoding="utf-8")
    if location == "baseline":
        if content == "empty":
            pytest.skip("Git cannot record an empty directory")
        git(repo, "add", ".")
        git(repo, "commit", "-m", "existing feature documents")
        git(repo, "checkout", "-b", "caller")
        git(repo, "rm", "-r", ".codexspec")
        git(repo, "commit", "-m", "caller omits documents")
    before = git(repo, "status", "--porcelain").stdout
    manager = WorkspaceManager(repo)
    with pytest.raises(AutomationError, match="feature_identity_collision"):
        manager.create(FEATURE, reuse=False)
    assert git(repo, "status", "--porcelain").stdout == before
    assert git(repo, "show-ref", "--verify", "--quiet", "refs/heads/" + FEATURE, check=False).returncode == 1
    assert not (manager.parent / FEATURE).exists()
    assert not (manager.records / (FEATURE + ".json")).exists()


@pytest.mark.parametrize("boundary", ["worktree-parent", "artifact-parent"])
def test_default_worktree_rejects_junction_classification_model(tmp_path, monkeypatch, boundary):
    repo = make_repo((tmp_path / "repo").resolve())
    manager = WorkspaceManager(repo)
    outside = tmp_path.resolve() / "outside"
    outside.mkdir()
    if boundary == "artifact-parent":
        data = manager.create(FEATURE, reuse=False)
        redirect = Path(data["feature_dir"]).parent
        shutil.rmtree(redirect)
    else:
        redirect = manager.parent
    try:
        redirect.symlink_to(outside, target_is_directory=True)
    except OSError:
        pytest.skip("Directory symlink creation unavailable; native junction coverage is separate")
    original_lstat = Path.lstat
    original_is_symlink = Path.is_symlink

    def modeled_lstat(path, *args, **kwargs):
        value = original_lstat(path, *args, **kwargs)
        if path == redirect:
            return SimpleNamespace(st_mode=stat.S_IFDIR | 0o755, st_file_attributes=0x400)
        return value

    monkeypatch.setattr(Path, "lstat", modeled_lstat)
    monkeypatch.setattr(Path, "is_symlink", lambda path: False if path == redirect else original_is_symlink(path))
    with pytest.raises(AutomationError, match="occupied|unsafe"):
        manager.create(FEATURE, reuse=boundary == "artifact-parent")
    assert list(outside.iterdir()) == []
    if boundary == "worktree-parent":
        assert git(repo, "show-ref", "--verify", "--quiet", "refs/heads/" + FEATURE, check=False).returncode == 1


@pytest.mark.parametrize("setting", ["", "workflow:\n  worktrees: true\n"])
def test_new_name_cli_rejects_directory_and_explicit_resume_preserves_record(tmp_path, monkeypatch, setting):
    from typer.testing import CliRunner

    import codexspec

    repo = make_repo((tmp_path / "repo").resolve())
    existing = repo / ".codexspec/specs" / FEATURE
    existing.mkdir(parents=True)
    (existing / "requirements.md").write_text("confirmed\n", encoding="utf-8")
    (repo / ".codexspec/config.yml").write_text(setting, encoding="utf-8")
    monkeypatch.chdir(repo)
    monkeypatch.setattr(codexspec, "feature_name", lambda name: FEATURE)
    result = CliRunner().invoke(codexspec.app, ["_worktree-helper", "create", "--name", "fixture"])
    assert result.exit_code != 0 and "feature_identity_collision" in result.output
    assert (existing / "requirements.md").read_text(encoding="utf-8") == "confirmed\n"
    # A distinct new identity can be allocated, then explicitly continued.
    other = FEATURE.replace("0000aa", "0000ab")
    manager = WorkspaceManager(repo)
    data = manager.create(other, reuse=False)
    record = Path(data["requirements_file"])
    record.write_text("continued\n", encoding="utf-8")
    resumed = CliRunner().invoke(codexspec.app, ["_worktree-helper", "create", "--feature", other])
    assert resumed.exit_code == 0, resumed.output
    assert record.read_text(encoding="utf-8") == "continued\n"


@pytest.mark.skipif(os.name != "nt", reason="Requires native Windows directory junctions")
@pytest.mark.parametrize("boundary", ["worktree-parent", "artifact-parent"])
def test_native_windows_delegated_junction_denies_writes(tmp_path, boundary):
    repo = make_repo((tmp_path / "repo").resolve())
    manager = WorkspaceManager(repo)
    outside = tmp_path.resolve() / "outside"
    outside.mkdir()
    if boundary == "artifact-parent":
        data = manager.create(FEATURE, reuse=False)
        redirect = Path(data["feature_dir"]).parent
        shutil.rmtree(redirect)
    else:
        redirect = manager.parent
    result = subprocess.run(["cmd", "/c", "mklink", "/J", str(redirect), str(outside)], capture_output=True)
    assert result.returncode == 0, result.stdout + result.stderr
    try:
        with pytest.raises(AutomationError, match="occupied|unsafe"):
            manager.create(FEATURE, reuse=boundary == "artifact-parent")
        assert list(outside.iterdir()) == []
    finally:
        # rmdir removes the junction itself, never its target.
        redirect.rmdir()
