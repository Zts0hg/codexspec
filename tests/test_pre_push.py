"""Local commits test products. Outgoing Git trees must also have synchronized copies."""

import os
import shutil
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

from codexspec.installations.metadata import managed_path, metadata_bytes
from codexspec.integrations.claude import ClaudeIntegration
from codexspec.integrations.codex import CodexIntegration
from internal import pre_push
from internal.ci_policy import Objects
from tests import run_pytest
from tests.automation_test_support import git, make_bare_remote, make_repo, sanitized_git_env

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.self_bootstrap
def test_repository_installation_matches_sources():
    pre_push.check_copies(ROOT)


@pytest.mark.parametrize(
    ("arguments", "installed", "mode", "defer"),
    [
        ([], True, None, False),
        (["--local-commit"], False, None, False),
        (["--local-commit"], True, "CI", False),
        (["--local-commit"], True, "CODEXSPEC_FULL_CHECKS", False),
        (["--local-commit"], True, None, True),
    ],
)
def test_only_local_hook_with_push_protection_defers_parity(monkeypatch, arguments, installed, mode, defer):
    for key in ("CODEXSPEC_FULL_CHECKS", "CI"):
        monkeypatch.delenv(key, raising=False)
    if mode:
        monkeypatch.setenv(mode, "1")
    monkeypatch.setattr(pre_push, "installed", lambda: installed)
    with (
        patch.object(run_pytest, "sanitized_git_env", return_value={}),
        patch.object(run_pytest, "_pytest_command", side_effect=lambda args: ["uv", *args]),
        patch.object(subprocess, "run") as run,
    ):
        run.return_value.returncode = 1
        assert run_pytest.main([*arguments, "-x"]) == 1
    assert run.call_args.args[0] == (["uv", "-m", "not self_bootstrap", "-x"] if defer else ["uv", "-x"])
    assert ("CODEXSPEC_TEST_COMMAND_INSTALL" in run.call_args.kwargs["env"]) is defer


def install(repo):
    env = sanitized_git_env()
    return subprocess.run(
        [sys.executable, "-m", "internal.pre_push", "--install"],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
    )


def hook_repo(tmp_path):
    repo = make_repo(tmp_path / "local repo")
    (repo / "internal").mkdir()
    for name in ("ci_policy", "command_template_fragments", "pre_push"):
        shutil.copyfile(ROOT / f"internal/{name}.py", repo / f"internal/{name}.py")
    return repo


def test_install_leaves_custom_hooks_intact(tmp_path):
    repo = hook_repo(tmp_path)
    hook = repo / ".git/hooks/pre-push"
    hook.write_bytes(b"# other hook\n")
    assert install(repo).returncode
    assert hook.read_bytes() == b"# other hook\n"
    git(repo, "config", "core.hooksPath", str(repo / "custom"))
    assert install(repo).returncode
    assert not (repo / "custom").exists()


def sample(repo):
    templates = repo / "templates/commands"
    templates.mkdir(parents=True)
    for name in ("cleanup.md", "commit-staged.md"):
        shutil.copyfile(ROOT / "templates/commands" / name, templates / name)
    with patch("codexspec.integrations.codex.sys", platform="linux"):
        ClaudeIntegration().install(repo, templates, force=True)
        CodexIntegration().install_skills(repo, templates, force=True)
    authoring = repo / "internal/command_templates"
    (authoring / "fragments").mkdir(parents=True)
    (authoring / "fragments/.gitkeep").touch()
    (authoring / "sources").mkdir()
    shutil.copyfile(templates / "cleanup.md", authoring / "sources/cleanup.md")
    scripts = repo / ".codexspec/scripts"
    scripts.mkdir(parents=True, exist_ok=True)
    source = repo / "src/codexspec"
    source.mkdir(parents=True)
    for renderer in pre_push.RENDERERS:
        (source / renderer).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / "src/codexspec" / renderer, source / renderer)
    for helper, module in (("cleanup", "cleanup"), ("commit-staged", "commit")):
        runtime = f"{module}_runtime.py"
        shutil.copyfile(ROOT / "src/codexspec" / runtime, source / runtime)
        shutil.copyfile(source / runtime, scripts / f"{helper}-helper.py")
    for name in ("AGENTS.md", "CLAUDE.md", ".codexspec/.gitignore"):
        (repo / name).write_bytes(b"\n")
    files = {}
    for path in repo.rglob("*"):
        name = path.relative_to(repo).as_posix()
        if path.is_file() and managed_path(name):
            files[name] = path.read_bytes().replace(b"\r\n", b"\n")
            path.write_bytes(files[name])
    (repo / ".codexspec/installation.json").write_bytes(metadata_bytes("0.7.34", "both", "en", files))
    git(repo, "add", "-f", "--", "templates", "src", "AGENTS.md", "CLAUDE.md", ".codexspec", ".claude", ".agents")
    git(repo, "add", "-f", "--", "internal/command_templates")
    git(repo, "commit", "-m", "test: synchronized product")


def test_native_push_checks_each_tip_including_tags_without_using_dirty_files(tmp_path, monkeypatch):
    repo = hook_repo(tmp_path)
    remote = make_bare_remote(tmp_path / "remote.git", repo)
    monkeypatch.setenv("PATH", os.pathsep.join([str(Path(sys.executable).parent), os.environ["PATH"]]))
    sample(repo)
    for _ in range(2):
        result = install(repo)
        assert not result.returncode, result.stderr

    git(repo, "tag", "-a", "good", "-m", "verified")
    command = repo / "internal/command_templates/sources/cleanup.md"
    original = command.read_bytes()
    command.write_bytes(original + b"\nChanged instructions\n")
    git(repo, "commit", "-am", "docs: change command")
    git(repo, "tag", "stale")
    command.write_bytes(original)  # Local repair must not mask the committed mismatch.
    git(repo, "add", "internal/command_templates")
    index = repo / ".git/index"
    before = index.read_bytes()
    result = git(repo, "push", str(remote), "refs/tags/good", "stale", check=False)
    assert result.returncode and "cleanup.md" in result.stderr, result.stderr
    assert result.stderr.count("Checking repository copies at") == 2
    assert index.read_bytes() == before
    assert not git(remote, "tag").stdout
    git(repo, "commit", "-m", "docs: restore synchronized command")
    command.write_bytes(b"uncommitted")
    git(repo, "push", str(remote), "main", "refs/tags/good")
    git(repo, "push", str(remote), ":refs/tags/good")
    assert not git(remote, "tag").stdout
    assert command.read_bytes() == b"uncommitted"


@pytest.mark.parametrize(
    "name",
    [
        ".codexspec/scripts/cleanup-helper.py",
        ".codexspec/installation.json",
        "src/codexspec/integrations/codex.py",
        ".agents/skills/codexspec-cleanup/SKILL.md",
        ".claude/commands/codexspec/cleanup.md",
    ],
)
def test_unsynchronized_shared_installation_blocks_push(tmp_path, name):
    repo = make_repo(tmp_path / "project")
    sample(repo)
    (repo / name).write_bytes(b"{}")
    git(repo, "commit", "-am", "test: stale installation")
    oid = git(repo, "rev-parse", "HEAD").stdout.strip().encode()
    with pytest.raises(ValueError):
        pre_push.check_updates(Objects(repo), [b"HEAD " + oid + b" main " + b"0" * 40])
