"""Marketplace-only installs load the same commit rule without project init."""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from codexspec.commands.installer import install_commands_to_subdir
from tests.automation_test_support import git, make_repo

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("installation", ["plugin", "init"])
@pytest.mark.parametrize("repository", [False, True])
def test_session_start_emits_commit_rule_without_cli(tmp_path, installation, repository, command_installation):
    from codexspec.commit_guidance import render_commit_guidance, render_plugin_guidance
    from codexspec.specs_context import render_specs_context

    plugin = tmp_path / "plugin cache ' $ space"
    if installation == "plugin":
        # The development bundle uses the repository root; the published
        # marketplace continues selecting the preceding tag until release.
        source = command_installation
        commands = Path(".claude/commands/codexspec")
        shutil.copytree(source / commands, plugin / commands)
        assert (plugin / commands / "commit-staged.md").is_file()
        hook_file = plugin / commands / "hooks/hooks.json"
    else:
        install_commands_to_subdir(plugin, ROOT / "templates/commands", force=True)
        hook_file = plugin / "hooks/hooks.json"
    project = tmp_path / "project"
    if repository:
        make_repo(project)
        (project / "README.md").write_text("staged\n")
        git(project, "add", "README.md")
        before = git(project, "write-tree").stdout, git(project, "rev-parse", "HEAD").stdout
    else:
        project.mkdir()
    original = {p.relative_to(project): p.read_bytes() for p in project.rglob("*") if p.is_file()}
    config = json.loads(hook_file.read_text())
    handlers = config["hooks"]["SessionStart"]
    assert len(handlers) == 1 and handlers[0].get("matcher", "") == ""
    (hook,) = handlers[0]["hooks"]
    env = os.environ.copy()
    env["PATH"] = os.pathsep.join([str(Path(shutil.which("git")).parent), os.defpath])
    assert shutil.which("codexspec", path=env["PATH"]) is None
    result = subprocess.run(
        [hook["command"], *hook["args"]],
        cwd=project,
        env=env,
        input='{"source":"startup"}',
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == render_plugin_guidance() + "\n"
    assert render_commit_guidance("/codexspec:commit-staged") in result.stdout
    assert render_specs_context() in result.stdout
    assert result.stdout.count("<!-- CODEXSPEC SPECS START -->") == 1
    assert "Before creating an authorized Git commit" in result.stdout
    assert "Command\navailability alone is not an invocation" in result.stdout
    assert {p.relative_to(project): p.read_bytes() for p in project.rglob("*") if p.is_file()} == original
    if repository:
        assert (git(project, "write-tree").stdout, git(project, "rev-parse", "HEAD").stdout) == before


@pytest.mark.parametrize("link", ["file", "directory", "hardlink"])
def test_plugin_hook_install_rejects_shared_destination(tmp_path, link):
    from codexspec.commit_guidance import install_plugin_commit_guidance
    from codexspec.commit_runtime import AutomationError

    outside = tmp_path / "outside"
    outside.mkdir()
    sentinel = outside / "hooks.json"
    sentinel.write_text("caller-owned")
    plugin = tmp_path / "plugin"
    plugin.mkdir()
    if link == "directory":
        (plugin / "hooks").symlink_to(outside, target_is_directory=True)
    else:
        (plugin / "hooks").mkdir()
        target = plugin / "hooks/hooks.json"
        if link == "hardlink":
            os.link(sentinel, target)
        else:
            target.symlink_to(sentinel)
    with pytest.raises(AutomationError, match="linked_commit_guidance|shared_commit_guidance"):
        install_plugin_commit_guidance(plugin)
    assert sentinel.read_text() == "caller-owned"
