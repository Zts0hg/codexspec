"""Execute installed semantic reads and optional-context helper contracts."""

import json
import os
import re
import shlex
import shutil
import subprocess
from pathlib import Path

import pytest
from typer.testing import CliRunner

from codexspec import app
from tests.automation_test_support import git, make_repo

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("policy", ["diff", "local", "gitmodules"])
@pytest.mark.parametrize("host", ["codex", "claude"])
def test_prescribed_semantic_reads_include_gitlinks(tmp_path, policy, host):
    repo = make_repo(tmp_path / "repo")
    first = git(repo, "rev-parse", "HEAD").stdout.strip()
    (repo / "ordinary.txt").write_text("one\n")
    git(repo, "add", ".")
    git(repo, "commit", "-m", "second object")
    second = git(repo, "rev-parse", "HEAD").stdout.strip()
    (repo / ".gitmodules").write_text('[submodule "module"]\n path = module\n url = https://example.invalid/module\n')
    git(repo, "add", ".gitmodules")
    git(repo, "update-index", "--add", "--cacheinfo", "160000," + first + ",module")
    git(repo, "commit", "-m", "baseline")
    baseline = git(repo, "rev-parse", "HEAD").stdout.strip()
    git(repo, "branch", "baseline")
    if policy == "diff":
        git(repo, "config", "diff.ignoreSubmodules", "all")
    elif policy == "local":
        git(repo, "config", "submodule.module.ignore", "all")
    else:
        git(repo, "config", "-f", ".gitmodules", "submodule.module.ignore", "all")
    git(repo, "update-index", "--cacheinfo", "160000," + second + ",module")
    (repo / "ordinary.txt").write_text("two\n")
    git(repo, "add", "ordinary.txt")
    index = (repo / ".git/index").read_bytes()
    config = (repo / ".git/config").read_bytes()

    def commands(name):
        path = (
            ROOT / f".agents/skills/codexspec-{name}/SKILL.md"
            if host == "codex"
            else ROOT / f".claude/commands/codexspec/{name}.md"
        )
        return re.findall(r"`(git diff[^`\n]*)`", path.read_text(encoding="utf-8"))

    staged = commands("commit-staged")
    assert len(staged) == 2
    for command in staged:
        result = git(repo, *shlex.split(command)[1:])
        assert "ordinary.txt" in result.stdout and "module" in result.stdout
    assert (repo / ".git/index").read_bytes() == index
    git(repo, "-c", "diff.ignoreSubmodules=none", "-c", "submodule.module.ignore=none", "commit", "-m", "mixed change")
    count = 0
    for name in ("pr", "release-notes"):
        for command in commands(name):
            command = command.replace("<target-branch>", "baseline").replace("<from>", baseline).replace("<to>", "HEAD")
            result = git(repo, *shlex.split(command)[1:])
            assert "ordinary.txt" in result.stdout and "module" in result.stdout
            count += 1
    assert count == 3
    assert (repo / ".git/config").read_bytes() == config


@pytest.mark.parametrize("setting,success", [("", False), ("true", False), ("false", True)])
def test_onboard_routing_non_git_policy(tmp_path, monkeypatch, setting, success):
    project = tmp_path / "project"
    project.mkdir()
    (project / ".codexspec").mkdir()
    config = "version: '1.0'\n"
    if setting:
        config += "workflow:\n  worktrees: " + setting + "\n"
    (project / ".codexspec/config.yml").write_text(config)
    monkeypatch.chdir(project)
    result = CliRunner().invoke(app, ["_worktree-helper", "route"])
    assert (result.exit_code == 0) is success, result.output
    data = json.loads(result.output)
    assert data["status"] == ("ready" if success else "blocked")
    assert not (project / ".git").exists()
    assert not (project / ".codexspec/profile").exists()
    assert (project / ".codexspec/config.yml").read_text() == config


@pytest.mark.parametrize("runtime", ["bash", "powershell"])
@pytest.mark.parametrize("policy", ["diff", "local", "gitmodules"])
@pytest.mark.parametrize("selector", ["staged", "default", "committed", "root", "merge"])
def test_submodule_inventory_selector_policies(tmp_path, runtime, policy, selector):
    if runtime == "bash" and os.name == "nt":
        pytest.skip("Bash resolver is POSIX-only")
    if runtime == "powershell" and not shutil.which("pwsh"):
        pytest.skip("PowerShell runtime is unavailable")
    repo = make_repo(tmp_path / "repo")
    first = git(repo, "rev-parse", "HEAD").stdout.strip()
    (repo / "extra.txt").write_text("second object\n")
    git(repo, "add", ".")
    git(repo, "commit", "-m", "second object")
    second = git(repo, "rev-parse", "HEAD").stdout.strip()
    (repo / ".gitmodules").write_text('[submodule "module"]\n path = module\n url = https://example.invalid/module\n')
    if policy == "gitmodules":
        git(repo, "config", "-f", ".gitmodules", "submodule.module.ignore", "all")
    git(repo, "add", ".gitmodules")
    git(repo, "update-index", "--add", "--cacheinfo", "160000," + first + ",module")
    git(repo, "commit", "-m", "module baseline")
    git(repo, "branch", "baseline")
    if policy == "diff":
        git(repo, "config", "diff.ignoreSubmodules", "all")
    elif policy == "local":
        git(repo, "config", "submodule.module.ignore", "all")
    if selector == "root":
        git(repo, "checkout", "--orphan", "root-module")
        git(repo, "read-tree", "--empty")
    elif selector == "merge":
        git(repo, "checkout", "-b", "topic")
    git(repo, "update-index", "--add", "--cacheinfo", "160000," + second + ",module")
    if selector == "staged":
        args = ["--uncommitted"]
    else:
        git(
            repo,
            "-c",
            "diff.ignoreSubmodules=none",
            "-c",
            "submodule.module.ignore=none",
            "commit",
            "-m",
            "record module",
        )
        if selector == "merge":
            git(repo, "checkout", "main")
            git(repo, "commit", "--allow-empty", "-m", "main history")
            git(repo, "merge", "--no-ff", "topic", "-m", "integrate module")
        if selector in ("root", "merge"):
            args = ["--commit", git(repo, "rev-parse", "HEAD").stdout.strip()]
        elif selector == "committed":
            args = ["--committed", "--base", "baseline"]
        else:
            args = ["--base", "baseline"]
    command = (
        ["bash", str(ROOT / "scripts/bash/review-context.sh")]
        if runtime == "bash"
        else ["pwsh", "-NoProfile", "-File", str(ROOT / "scripts/powershell/review-context.ps1")]
    )
    result = subprocess.run([*command, *args], cwd=repo, capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
    data = json.loads(result.stdout)
    entry = next(x for x in data["inventory"] if x["path"] == "module")
    assert entry["kind"] == "submodule"
    assert entry["object_mode"] == "160000"


@pytest.mark.skipif(os.name == "nt", reason="Bash prerequisite entry")
@pytest.mark.parametrize("with_plan", [False, True])
def test_checklist_optional_plan_and_required_task_callers(tmp_path, with_plan):
    repo = make_repo(tmp_path / "repo")
    feature = repo / ".codexspec/specs/2026-1202-1200aa-checklist"
    feature.mkdir(parents=True)
    (feature / "spec.md").write_text("specification\n")
    if with_plan:
        (feature / "plan.md").write_text("plan\n")
    script = ROOT / "scripts/bash/check-prerequisites.sh"

    def run(*args):
        return subprocess.run(
            [str(script), "--json", "--feature", str(feature), *args],
            cwd=repo,
            capture_output=True,
            text=True,
            timeout=15,
        )

    result = run("--paths-only")
    assert result.returncode == 0, result.stdout + result.stderr
    data = json.loads(result.stdout)
    assert Path(data["FEATURE_DIR"]).resolve() == feature.resolve()
    assert ("plan.md" in data["AVAILABLE_DOCS"]) is with_plan
    assert run("--require-tasks").returncode != 0
    if with_plan:
        (feature / "tasks.md").write_text("tasks\n")
        assert run("--require-tasks").returncode == 0
    source = (ROOT / "internal/command_templates/sources/checklist.md").read_text(encoding="utf-8")
    assert "--json --paths-only" in source and "-Json -PathsOnly" in source
    assert "its `spec.md` exist" in source and "same feature directory" in source
    assert "omits `AVAILABLE_DOCS`" in source
