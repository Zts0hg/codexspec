"""Exercise the host handoff and a mixed feature against the real private protocols."""

import json
import os
import shutil
from pathlib import Path

import pytest

from internal.command_template_fragments import render_sources
from tests.cleanup_support import (
    FEATURE,
    HELPER,
    ROOT,
    approval,
    git,
    inspect,
    invoke,
    pristine_repos,
    sanitized_git_env,
    setup_repo,
    workspace,
)


@pytest.fixture(scope="module")
def _projects(tmp_path_factory, isolated_git_config):
    return pristine_repos(tmp_path_factory, isolated_git_config)


@pytest.fixture
def repo(tmp_path, monkeypatch, _projects):
    return _projects(tmp_path, monkeypatch)


@pytest.fixture
def project(repo):
    """The installation root for cases without a separate enclosing checkout."""
    return repo


def rendered():
    directory = ROOT / "internal/command_templates"
    return {
        path.stem: data.decode()
        for path, data in render_sources(directory / "sources", directory / "fragments").items()
    }


def in_order(text, *steps):
    start = 0
    for step in steps:
        start = text.index(step, start) + len(step)


def test_s2a_one_handoff_for_both_modes_and_the_repair_loop():
    commands = rendered()
    sections = []
    for name, heading, following in (
        ("review-code", "## Review round lifetime", "## Mode Dispatch"),
        ("implement-tasks", "#### Review round lifetime", "#### 7.1 Invoke the Complete Feature Gate"),
    ):
        text = commands[name]
        assert heading in text.splitlines() and following in text.splitlines()
        assert text.index(heading) < text.index(following)
        sections.append(" ".join(text.split(heading, 1)[1].split(following, 1)[0].split()))
    standalone, workflow = sections
    assert standalone == workflow
    in_order(
        workflow,
        "before baseline access",
        "reserves a private area",
        "cleanup-helper.py",
        "Keep the private `token`",
        "logs, receipts, obligations and ledgers independently outside",
        "Wait for **every consumer**",
        "to exit",
        "Verify evidence independently",
        "archiving the result",
        "verify the complete deliverable can be returned without the copy",
        "invoke `finish`",
        '"consumers_done":true,"evidence_saved":true,"accepted":true',
        "independent of verdict",
        "Keep live rounds active",
        "`hold` set to `reproduction`",
        "incomplete handoff never authorizes release",
        "unavailable",
        "Never improvise deletion",
    )

    def procedure(name):
        return " ".join((ROOT / f"templates/review-code/{name}.md").read_text(encoding="utf-8").split())

    in_order(procedure("common"), "Review round lifetime", "confirm exit for handoff", "coordinator alone owns release")
    in_order(
        procedure("change-review"),
        "### Review State Store",
        "`manifest.json`",
        "validated resolver manifest",
        "`--uncommitted`",
        "reserves `rounds/<round>/work/`",
        "before accessing any shared baseline",
        "verification evidence outside",
        "for caller handoff",
        "verify independent delivery before release",
    )
    in_order(procedure("quality-assessment"), "standalone round handoff", "remain usable after release")


def test_standalone_audit_handoff_binds_only_the_declared_scorecard_and_logs():
    lifetime = ROOT / "internal/command_templates/fragments/review-lifetime.md"
    in_order(
        " ".join(lifetime.read_text(encoding="utf-8").split()),
        "begin",
        'For `--audit` always send `{"uses":[]}` without a feature',
        "Never call `bind-result` for an audit or emit a defect envelope",
        "self-contained scorecard as `report.md`",
        "`.log` or `.txt` files in the same directory",
        "Wait for **every consumer**",
        "invoke `finish`",
        '"consumers_done":true,"evidence_saved":true,"accepted":true',
        'For an accepted audit, add `"audit_files":["report.md"]`',
        "List every audit file by name",
        "Exclude `work/` and `owner.json`",
        "handoff receipt",
        "Omit `audit_files` for other reviews and holds",
    )


def test_cleanup_selections_and_delivery():
    text = " ".join(rendered()["cleanup"].split())
    in_order(
        text,
        "## Read-only inventory",
        "inspect",
        "scope",
        "feature",
        "merged",
        "merge_evidence",
        "squash",
        "later commits",
        "equivalence",
        "default_tip",
        "evidence",
        "## Authorization",
        "all verified",
        "one explicit approval",
        "## Execution",
    )
    for term in ("--feature", "--branches", "--cache", "independent checkout", "auto-dev", "maintenance"):
        assert term in text
    assert "every root in `repositories`" in text
    for canceled in ("discard_tip", "delete_ref", "tracking_tip", "remove-ledger", "delete_ledger"):
        assert canceled not in text


def test_whole_feature_directory_and_independent_standalone_selection():
    text = " ".join(rendered()["cleanup"].split())
    in_order(
        text,
        "features/<full-feature-name>/",
        "one selection",
        "unfinished",
        "fresh complete review",
        "standalone/",
        "completed",
        "idle",
        "explicit selection",
        "verified audit receipt",
        "## Authorization",
        "## Execution",
        "remove-feature-cache",
        "dependencies_clear",
        "remove-result",
        "delete_result",
        "fingerprint",
    )
    assert "release-hold" in text and "release_hold" in text
    assert "prune_warning" in text and "retained" in text
    in_order(
        text,
        "## Report and retry",
        "reinspect",
        "removed",
        "moved",
        "retained",
        "failed",
        "pending",
        "bytes_before",
        "bytes_after",
        "actual free space",
    )


def test_manual_cache_scope_is_independent_of_review_reuse():
    text = " ".join(rendered()["cleanup"].split())
    in_order(
        text,
        "features/<full-feature-name>/",
        "Git common directory",
        "same path",
        "individual rounds",
        "original logs",
        "fresh complete review",
        "reuse",
        "standalone/",
    )
    lifetime = (ROOT / "internal/command_templates/fragments/review-lifetime.md").read_text(encoding="utf-8")
    assert "Never use another feature's cache" in lifetime


def test_local_dependency_assessment_stays_offline_and_bound_to_each_check():
    text = " ".join(rendered()["cleanup"].split())
    in_order(
        text,
        "dependency_checks",
        "checkout",
        "read-only Git",
        "remote get-url",
        "rev-parse",
        "Never fetch or push",
        "direct dependency",
        "uncertain",
        "## Authorization",
        "dependencies_clear",
        "dependency_evidence",
        "each check ID",
        "reinspect",
    )


def test_preservation_before_removal_and_explicit_follow_up():
    text = " ".join(rendered()["cleanup"].split())
    in_order(
        text,
        "staged",
        "unstaged",
        "untracked",
        "ignored",
        "submodule",
        "classification",
        "preserve the checkout",
        "## Authorization",
        "## Execution",
        "conflict",
        "wait for the user's choice",
        "exclusive",
        "verify",
        "ignored",
        "uncertain",
        "recommendation",
        "decision",
        "explicitly requests a commit",
        "separate branch",
        "unrelated staging",
        "/codexspec:commit-staged",
        "verify delivery",
        "remove-worktree",
        "remove-registration",
        "remove-branch",
        "remove-record",
    )
    assert "disposable" in text and "no worktree" in text


def test_s5a_delivery_signals_end_of_review_ledger_use():
    policy = " ".join(rendered()["implement-tasks"].split())
    section = policy.split("Keep the loop ledger at", 1)[1].split("Continue while substantive progress", 1)[0]
    for term in (
        '"status":"active"',
        '"status":"complete"',
        "7.7",
        "pending",
        "obligations",
        "pending_maintenance",
        "consumers",
    ):
        assert term in section


def integration_steps():
    execution = " ".join(rendered()["cleanup"].split()).split("## Execution", 1)[1]
    return execution.split("### Requested follow-up", 1)[1].split("### Remove approved components", 1)[0]


def test_s9_require_original_graph_before_staged_analysis_and_each_integration():
    steps = integration_steps()
    before = steps.split("/codexspec:commit-staged", 1)[0]
    for term in ("before staging", "every commit", "both merge directions", "refs/replace/", "info/grafts", "stop"):
        assert term in before


@pytest.mark.parametrize("diverged", [False, True])
def test_s9_receiving_checkout_can_be_clean_but_hide_an_incoming_collision(repo, tmp_path, diverged):
    path, _ = workspace(repo)
    (repo / ".git/info/exclude").write_text("*.png\n")
    if diverged:
        (path / "side.txt").write_bytes(b"independent")
        git(path, "add", "side.txt")
        git(path, "commit", "-m", "test: diverge")
    receiver, source = (path, repo) if diverged else (repo, path)
    (source / "image.png").write_bytes(b"tracked")
    git(source, "add", "-f", "image.png")
    git(source, "commit", "-m", "test: incoming file")
    tip = git(source, "rev-parse", "HEAD").stdout.strip()
    hidden = receiver / "image.png"
    hidden.write_bytes(b"unique")
    assert not git(receiver, "status", "--porcelain").stdout
    incoming = git(receiver, "ls-tree", "-rz", "--name-only", tip).stdout.split("\0")
    ignored = git(receiver, "ls-files", "--others", "--ignored", "--exclude-standard", "-z").stdout.split("\0")
    assert (set(incoming) & set(ignored)) - {""} == {"image.png"}
    steps = integration_steps()
    preflight = steps.split("git merge", 1)[0].casefold()
    for term in ("receiving checkout", "ignored", "incoming tree", "ancestor", "collision", "before either merge"):
        assert term in preflight
    assert "--ff-only --no-overwrite-ignore" in steps and "--no-commit --no-ff --no-overwrite-ignore" in steps
    assert hidden.read_bytes() == b"unique"
    # Simulate a separately approved transfer, then repeat the preflight.
    saved = tmp_path / "preserved.png"
    hidden.rename(saved)
    assert saved.read_bytes() == b"unique" and not hidden.exists()
    flags = ["--no-commit", "--no-ff"] if diverged else ["--ff-only"]
    git(receiver, "merge", *flags, "--no-overwrite-ignore", tip)
    assert hidden.read_bytes() == b"tracked" and saved.read_bytes() == b"unique"


def test_local_proposal_distinguishes_tracking_and_verified_rewrites():
    inventory = " ".join(rendered()["cleanup"].split()).split("## Authorization", 1)[0]
    for term in ("`tracking`", "before pushing", "stale", "unknown remote", "`recovery`", "each commit", "unique work"):
        assert term in inventory


def test_follow_up_uses_preview_and_the_same_guarded_index():
    in_order(
        integration_steps(),
        "commit-staged-helper.py",
        "snapshot",
        "/codexspec:commit-staged -p",
        "same worktree",
        "default_message",
        "analysis",
        "message",
        "committed",
    )
    steps = integration_steps()
    for term in ("commit-automatic-merge", "pre-merge-commit", "post-merge", "conflict resolution"):
        assert term in steps


def test_follow_up_automatic_merge_cli_requires_original_index(monkeypatch):
    from typer.testing import CliRunner

    from codexspec import app

    monkeypatch.setenv("GIT_INDEX_FILE", "unrelated-index")
    result = CliRunner().invoke(
        app,
        ["_commit-staged-helper", "commit-automatic-merge"],
        input=json.dumps({"analysis": {"merge_heads": ["a" * 40]}, "message": "merge"}),
    )
    assert result.exit_code == 1 and "automatic_merge_requires_original_merge_index" in result.stderr


def test_preserve_ignored_material_and_deliver_a_separate_follow_up(repo):
    import subprocess
    import sys

    from codexspec.worktrees import read_worktrees

    def commit_helper(action, body=None, *, refusal=None):
        helper = ROOT / "src/codexspec/commit_runtime.py"
        response = subprocess.run(
            [sys.executable, "-I", "-S", str(helper), action],
            input=json.dumps(body).encode(),
            cwd=follow_up,
            capture_output=True,
            env=sanitized_git_env(),
        )
        if refusal:
            assert response.returncode == 1 and refusal in response.stderr, response
            return
        assert response.returncode == 0, response.stderr
        return json.loads(response.stdout)

    def finalize(analysis, message, action="commit"):
        assert read_worktrees(follow_up / ".codexspec/config.yml")
        assert Path(analysis["workspace"]) == follow_up
        assert (
            Path(analysis["index_file"])
            == Path(git(follow_up, "rev-parse", "--absolute-git-dir").stdout.strip()) / "index"
        )
        assert commit_helper("snapshot") == analysis
        result = commit_helper(action, {"analysis": analysis, "message": message})
        assert result["state"] == "committed"
        return result

    path, marker = workspace(repo)
    record = path / ".codexspec" / "specs" / FEATURE / "requirements.md"
    record.parent.mkdir(parents=True)
    record.write_text("Feature delivered\n")
    git(path, "add", ".codexspec")
    git(path, "commit", "-m", "feat: deliver original change")
    git(repo, "merge", "--ff-only", FEATURE)
    original = git(repo, "rev-parse", FEATURE).stdout
    (repo / ".git/info/exclude").write_text("*.png\n")
    asset = path / "unique.png"
    asset.write_bytes(b"illustration")
    existing = repo / asset.name
    existing.write_bytes(b"other")
    pending = path / "regression.py"
    pending.write_bytes(b"assert 2 + 2 == 4\n")
    (repo / "unrelated").write_text("staged")
    git(repo, "add", "unrelated")
    staging = git(repo, "diff", "--cached", "--binary").stdout

    (row,) = inspect(repo, "branches", FEATURE)
    assert row["changes"]["ignored"] == ["unique.png"] and not row["operation"]
    assert row["changes"]["untracked"] == ["regression.py"]
    # Stop at the collision until a distinct destination is chosen.
    with pytest.raises(FileExistsError), existing.open("xb"):
        pytest.fail("the existing version must remain intact")
    assert existing.read_bytes() != asset.read_bytes()
    destination = repo / "approved.png"
    saved = repo / pending.name
    for source, target in ((asset, destination), (pending, saved)):
        with target.open("xb") as stream:
            stream.write(source.read_bytes())
        shutil.copymode(source, target)
        assert target.read_bytes() == source.read_bytes() and target.stat().st_mode == source.stat().st_mode
        if source == asset:
            git(repo, "check-ignore", "--", target.name)
        source.unlink()
    assert git(repo, "diff", "--cached", "--binary").stdout == staging
    assert git(repo, "ls-files", "--others", "--exclude-standard").stdout.strip() == saved.name

    # The user now asks to commit only the regression test.
    follow_up = repo.parent / "follow-up"
    git(repo, "worktree", "add", "-b", "preserve-test", str(follow_up), "main")
    copy = follow_up / saved.name
    shutil.copy2(saved, copy)
    git(follow_up, "add", "--", copy.name)
    analysis = commit_helper("snapshot")
    commit_helper(
        "commit-automatic-merge",
        {"analysis": analysis, "message": "test: cover regression"},
        refusal=b"automatic_merge_requires_original_merge_index",
    )
    committed = finalize(analysis, "test: cover regression")
    assert git(repo, "diff", "--cached", "--binary").stdout == staging
    assert git(repo, "diff", "--name-only", "main", committed["commit"]).stdout.splitlines() == [saved.name]
    # The receiving checkout is occupied. Keep both copies until its owner finishes.
    assert saved.read_bytes() == copy.read_bytes()
    git(repo, "commit", "-m", "chore: finish unrelated change")
    assert git(repo, "merge", "--ff-only", "preserve-test", check=False).returncode
    assert saved.is_file() and follow_up.is_dir() and marker.is_file()
    git(follow_up, "merge", "--no-commit", "--no-ff", "--no-overwrite-ignore", "main")
    merge = commit_helper("snapshot")
    assert committed["commit"] == merge["head"] and saved.read_bytes() == copy.read_bytes()
    assert merge["merge_heads"] == [git(repo, "rev-parse", "main").stdout.strip()]
    hooks = repo / ".git/hooks"
    events = repo.parent / "merge-events"

    def hook(name, script):
        target = hooks / name
        target.write_text("#!/bin/sh\n" + script + "\n", encoding="utf-8", newline="\n")
        target.chmod(0o755)

    hook("pre-merge-commit", "echo merge-policy-refused >&2; exit 1")
    message = "chore: integrate unrelated change"
    action = "commit-automatic-merge"
    commit_helper(action, {"analysis": merge, "message": message}, refusal=b"merge-policy-refused")
    assert commit_helper("snapshot") == merge and git(repo, "diff", "--cached", "--quiet").returncode == 0
    hook("pre-merge-commit", "echo allowed >> ../merge-events")
    hook("prepare-commit-msg", 'echo "$2 $(basename "$1")" >> ../merge-events')
    hook("post-merge", 'echo "merged $1" >> ../merge-events')
    integrated = finalize(merge, message, action)
    assert events.read_text().splitlines() == ["allowed", "merge MERGE_MSG", "merged 0"]
    assert git(repo, "show", integrated["commit"] + ":" + saved.name).stdout.encode() == saved.read_bytes()
    saved.unlink()
    git(repo, "merge", "--ff-only", "--no-overwrite-ignore", integrated["commit"])
    assert saved.read_bytes() == copy.read_bytes()
    git(repo, "merge-base", "--is-ancestor", committed["commit"], "main")
    git(repo, "worktree", "remove", str(follow_up))
    git(repo, "branch", "-d", "preserve-test")
    assert not follow_up.exists() and not git(repo, "branch", "--list", "preserve-test").stdout
    (row,) = inspect(repo, "branches", FEATURE)
    invoke(repo, "apply", approval(row, dependencies_clear=False), error="dependenc")
    assert path.is_dir()
    (fresh,) = inspect(repo, "branches", FEATURE)
    invoke(repo, "apply", approval(fresh))
    assert saved.read_bytes() == b"assert 2 + 2 == 4\n" and marker.exists() and not path.exists()
    assert destination.read_bytes() == b"illustration" and existing.read_bytes() == b"other"
    assert git(repo, "rev-parse", FEATURE).stdout == original


def test_s9_conflict_preserves_both_tips_and_working_files(repo):
    path, marker = workspace(repo)
    for checkout, text in ((repo, "main"), (path, "feature")):
        (checkout / "README.md").write_text(text)
        git(checkout, "commit", "-am", "docs: update example")
    tips = git(repo, "show-ref").stdout
    result = git(path, "merge", "--no-commit", "--no-ff", "main", check=False)
    assert result.returncode != 0
    conflicts = git(path, "ls-files", "--unmerged").stdout
    assert len(conflicts.splitlines()) == 3
    (repo / ".git/info/exclude").write_text("*.local\n")
    (path / "independent").write_bytes(b"in index")
    git(path, "add", "independent")
    (path / "independent").write_bytes(b"working copy")
    (path / "notes").write_bytes(b"personal")
    (path / "config.local").write_bytes(b"ignored")
    (row,) = inspect(repo, "branches", FEATURE)
    assert row.get("changes") == {
        "unmerged": ["README.md"],
        "staged": ["independent"],
        "unstaged": ["independent"],
        "untracked": ["notes"],
        "ignored": ["config.local"],
    }
    assert not row["operation"] and not row.get("snapshot") and "pending" in row["reason"]
    assert git(path, "ls-files", "--unmerged").stdout == conflicts
    assert git(path, "show", ":independent").stdout == "in index"
    assert (path / "independent").read_bytes() == b"working copy"
    assert marker.exists() and b"<<<<<<<" in (path / "README.md").read_bytes()
    assert tips == git(repo, "show-ref").stdout


SCRIPTS = Path(".codexspec/scripts/cleanup-helper.py")
PLUGIN = Path(".claude/commands/codexspec/cleanup-helper.py")


@pytest.mark.self_bootstrap
def test_s15a_repository_helpers_match_the_maintained_runtime():
    for destination in (SCRIPTS, PLUGIN):
        assert not (ROOT / destination).is_symlink()
        assert (ROOT / destination).read_bytes() == HELPER.read_bytes(), destination


@pytest.mark.parametrize("ai", ["claude", "codex", "both"])
def test_s15a_init_portable_and_recorded_for_each_host(repo, ai):
    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.installations.metadata import read_metadata
    from codexspec.installations.render import render_installation

    result = CliRunner().invoke(app, ["init", str(repo), "--force", "--ai", ai, "--lang", "zh-CN"])
    assert result.exit_code == 0, result.output
    files = read_metadata(repo)["files"]
    rendered_files = render_installation(repo, ai, "zh-CN")
    environment = sanitized_git_env()
    environment["PATH"] = os.pathsep.join((str(Path(shutil.which("git")).parent), os.defpath))
    assert shutil.which("codexspec", path=environment["PATH"]) is None
    for helper in (SCRIPTS, PLUGIN):
        if helper == PLUGIN and ai == "codex":
            assert not (repo / helper).exists()
            continue
        assert helper.as_posix() in files
        assert rendered_files[helper.as_posix()] == (repo / helper).read_bytes() == HELPER.read_bytes()
        result = invoke(repo, "inspect", {"scope": "all"}, helper=repo / helper, env=environment)
        assert result["branches"] == result["cache"] == []
    for path, expected, command in (
        (PLUGIN.with_name("cleanup.md"), ai != "codex", "/codexspec:commit-staged"),
        (Path(".agents/skills/codexspec-cleanup/SKILL.md"), ai != "claude", "$codexspec:commit-staged"),
    ):
        assert (repo / path).is_file() == expected
        if expected:
            text = (repo / path).read_text(encoding="utf-8")
            assert "评审缓存" in text and command in text and "cleanup-helper.py" in text


@pytest.mark.parametrize("destination", [SCRIPTS, PLUGIN])
def test_s15b_unsafe_helper_rejected_before_installation(repo, destination):
    from typer.testing import CliRunner

    from codexspec import app

    path = repo / destination
    path.parent.mkdir(parents=True)
    other = repo.parent / "owned-by-user"
    other.write_text("unrelated")
    os.link(other, path)
    result = CliRunner().invoke(app, ["init", str(repo), "--force", "--ai", "both"])
    assert result.exit_code != 0
    assert other.read_text() == "unrelated" and path.samefile(other)
    assert not (repo / ".codexspec/installation.json").exists()
    assert not (repo / ".agents/skills/codexspec-cleanup").exists()
    assert not (repo / PLUGIN.with_name("cleanup.md")).exists()


def test_s15b_missing_helper_cannot_silently_pass(tmp_path, monkeypatch):
    from codexspec import cleanup_runtime
    from codexspec.installations.render import render_installation

    monkeypatch.setattr(cleanup_runtime, "install_helper", lambda folder, **_kwargs: folder / SCRIPTS.name)
    with pytest.raises(ValueError, match="cleanup-helper"):
        render_installation(tmp_path.resolve(), "both", "en")


def test_s15a_each_catalog_advertises_the_full_interface():
    from codexspec.commands.installer import get_commands_metadata

    commands = {command["name"]: command for command in get_commands_metadata()}
    assert commands["cleanup"]["category"] == "git" and len(commands) == 28
    catalogs = list((ROOT / "templates/translations").glob("*.json"))
    descriptions = set()
    for path in catalogs:
        entry = json.loads(path.read_text(encoding="utf-8"))["cleanup"]
        descriptions.add(entry["description"])
        assert all(arg in entry["argument-hint"] for arg in ("--cache", "--branches", "--feature"))
        if path.stem == "en":
            assert "after delivery" in entry["description"] and "local" in entry["description"]
            assert "description: " + entry["description"] in rendered()["cleanup"]
        if path.stem == "zh-CN":
            assert "交付后" in entry["description"] and "本地" in entry["description"]
            assert commands["cleanup"]["description"] == entry["description"]
    assert len(descriptions) == len(catalogs) == 8


def test_s15b_unrecorded_plugin_helper_collision_is_protected(repo):
    from typer.testing import CliRunner

    from codexspec import app

    target = repo / PLUGIN
    target.parent.mkdir(parents=True)
    target.write_bytes(b"unrelated custom tool")
    result = CliRunner().invoke(app, ["init", str(repo), "--force", "--ai", "both"])
    assert result.exit_code != 0 and target.read_bytes() == b"unrelated custom tool"
    assert not (repo / ".codexspec").exists()


def test_s2a_preserve_round_ownership_marker_and_keep_tokens_private():
    commands = rendered()
    for name in ("review-code", "implement-tasks"):
        text = " ".join(commands[name].split())
        assert "Keep the private `token` out of messages, logs, mirrors and reviewer inputs" in text
        assert "Preserve the helper's ownership marker inside `work`" in text


def test_s9_inspection_and_integration_use_real_parents():
    text = " ".join(rendered()["cleanup"].split())
    assert "GIT_NO_REPLACE_OBJECTS=1" in text and "GIT_GRAFT_FILE" in text
    assert "history checks and integration" in text and "null device" in text


@pytest.mark.parametrize("ai", ["both", "codex", "claude"])
def test_s15a_init_accepts_safe_parent_relative_paths(tmp_path, monkeypatch, ai):
    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.installations.metadata import inspect_installation

    start = tmp_path.resolve() / "source"
    start.mkdir()
    monkeypatch.chdir(start)
    result = CliRunner().invoke(app, ["init", "../new-project", "--no-git", "--ai", ai, "--lang", "en"])
    target = start.parent / "new-project"
    assert result.exit_code == 0, (result.output, result.exception)
    assert inspect_installation(target).state == "consistent"
    assert (target / SCRIPTS).read_bytes() == HELPER.read_bytes()
    assert (target / PLUGIN).exists() == (ai != "codex")


def test_s15b_parent_normalization_does_not_hide_redirects(tmp_path, monkeypatch):
    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.commands.installer import install_commands_to_subdir
    from tests.cleanup_support import link

    start = tmp_path.resolve()
    real = start / "outside/sub"
    real.mkdir(parents=True)
    link(real, start / "alias")
    monkeypatch.chdir(start)
    unsafe = Path("alias/../attempt")
    result = CliRunner().invoke(app, ["init", str(unsafe), "--no-git", "--ai", "both"])
    assert result.exit_code != 0
    with pytest.raises(ValueError):
        install_commands_to_subdir(unsafe, ROOT / "templates/commands")
    assert not (start / "attempt").exists() and not (real.parent / "attempt").exists()


@pytest.mark.parametrize("integration", [True, False])
def test_s15b_direct_install_does_not_overwrite_a_custom_helper(tmp_path, integration):
    from codexspec.commands.installer import install_commands_to_subdir
    from codexspec.integrations.claude import ClaudeIntegration

    project = tmp_path.resolve()
    target = project / PLUGIN
    target.parent.mkdir(parents=True)
    target.write_bytes(b"project-specific script")
    templates = ROOT / "templates/commands"
    with pytest.raises(ValueError, match="cleanup-helper"):
        if integration:
            ClaudeIntegration().install(project, templates)
        else:
            install_commands_to_subdir(target.parent, templates)
    assert target.read_bytes() == b"project-specific script"
    assert list(target.parent.iterdir()) == [target]


@pytest.mark.parametrize(
    "destination", [PLUGIN, SCRIPTS, PLUGIN.with_name("cleanup.md"), Path(".agents/skills/codexspec-cleanup/SKILL.md")]
)
def test_s15b_upgrade_requires_prior_ownership_of_a_differing_helper(project, destination):
    from codexspec.installations.metadata import METADATA, metadata_bytes
    from codexspec.installations.upgrade import apply_plan, preflight, prepare_plan

    name = destination.as_posix()
    previous = {".codexspec/scripts/common.sh": b"previous helper"}
    managed = project / next(iter(previous))
    managed.parent.mkdir(parents=True)
    managed.write_bytes(next(iter(previous.values())))
    target = project / name
    target.parent.mkdir(parents=True, exist_ok=True)
    initial = b"preserve this custom script"
    target.write_bytes(initial)
    metadata = project / METADATA
    metadata.write_bytes(metadata_bytes("0.7.32", "both", "en", previous))
    git(project, "add", "-f", "--", name, *previous, METADATA)
    git(project, "commit", "-m", "test: custom helper tracked by Git")
    assert git(project, "status", "--porcelain").stdout == ""
    expected = HELPER.read_bytes() if name.endswith(".py") else b"new cleanup command"
    desired = previous | {name: expected}
    with pytest.raises(ValueError, match="cleanup"):
        prepare_plan(project, "0.7.33", "both", "en", desired)
    assert target.read_bytes() == initial and name not in json.loads(metadata.read_bytes())["files"]
    # Compare an actual managed upgrade with the same clean file.
    metadata.write_bytes(metadata_bytes("0.7.32", "both", "en", previous | {name: initial}))
    git(project, "commit", "-am", "test: record existing helper")
    plan = prepare_plan(project, "0.7.33", "both", "en", desired)
    preflight(plan)
    apply_plan(plan)
    assert target.read_bytes() == expected


def test_s15b_migration_leaves_noncommand_legacy_files_in_place(project):
    from typer.testing import CliRunner

    from codexspec import app

    old = project / ".claude/commands/codexspec.cleanup-helper.py"
    old.parent.mkdir(parents=True)
    old.write_bytes(b"custom Python file")
    result = CliRunner().invoke(app, ["init", str(project), "--no-git", "--force", "--ai", "claude", "--lang", "en"])
    assert result.exit_code == 0, result.output
    assert old.is_file() and old.read_bytes() == b"custom Python file"
    assert (project / PLUGIN).read_bytes() == HELPER.read_bytes()


@pytest.mark.parametrize("legacy", ["cleanup.md", "CleanUp.md", "codexspec.cleanup.md"])
def test_s15b_legacy_cleanup_command_is_never_adopted(project, legacy):
    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.commands.installer import detect_old_structure, migrate_old_commands
    from codexspec.installations.metadata import METADATA, metadata_bytes
    from codexspec.installations.render import render_installation

    old = project / ".claude/commands" / ("codexspec." + legacy)
    old.parent.mkdir(parents=True)
    old.write_bytes(b"my custom cleanup command")
    (project / METADATA).parent.mkdir()
    previous = {".codexspec/scripts/common.sh": b"old"}
    (project / METADATA).write_bytes(metadata_bytes("0.7.33", "claude", "en", previous))
    runner = CliRunner()
    result = runner.invoke(app, ["init", str(project), "--force", "--no-git", "--ai", "both", "--lang", "en"])
    assert result.exit_code == 0, (result.output, result.exception)
    assert old.exists() and old.read_bytes() == b"my custom cleanup command"
    current = PLUGIN.with_name("cleanup.md")
    installed = (project / current).read_bytes()
    assert installed == render_installation(project, "both", "en")[current.as_posix()]
    template = (ROOT / "templates/commands/cleanup.md").read_bytes().replace(b"\r\n", b"\n")
    assert installed in (template, template.replace(b"\n", b"\r\n"))
    assert old not in detect_old_structure(project / ".claude")
    assert not migrate_old_commands(project / ".claude", [old])
    assert old.read_bytes() == b"my custom cleanup command"


@pytest.mark.parametrize("mode", ["codex", "claude", "both"])
def test_s15b_nonforced_refresh_protects_edited_shared_helper(project, monkeypatch, initial_install, mode):
    from typer.testing import CliRunner

    from codexspec import app

    monkeypatch.chdir(project)
    runner = CliRunner()
    args = ["init", ".", "--no-git", "--ai", mode, "--lang", "en"]
    initial_install(project, runner, [*args, "--force"])
    helper = project / SCRIPTS
    helper.write_bytes(b"my uncommitted changes")
    # Refusal has to precede any other installation write.
    sentinel = helper.with_name("commit-staged-helper.py")
    sentinel.write_bytes(b"do not regenerate")
    original = {p: p.read_bytes() for p in (helper, sentinel, project / ".codexspec/installation.json")}
    result = runner.invoke(app, args, input="n\n")
    assert helper.read_bytes() == original[helper]
    assert result.exit_code != 0 and "cleanup-helper.py" in result.output
    assert all(p.read_bytes() == data for p, data in original.items())
    assert runner.invoke(app, [*args, "--force"]).exit_code == 0
    assert helper.read_bytes() == HELPER.read_bytes()


@pytest.mark.parametrize("owned", [False, True])
def test_s15b_language_update_respects_cleanup_command_ownership(project, monkeypatch, owned):
    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.installations.metadata import METADATA
    from codexspec.worktrees import write_worktrees

    runner = CliRunner()
    args = ["init", str(project), "--no-git", "--ai", "claude", "--force", "--lang", "en"]
    assert runner.invoke(app, args).exit_code == 0
    write_worktrees(project / ".codexspec/config.yml", False)
    name = PLUGIN.with_name("cleanup.md")
    path = project / name
    if not owned:
        inventory = json.loads((project / METADATA).read_bytes())
        del inventory["files"][name.as_posix()]
        (project / METADATA).write_text(json.dumps(inventory), encoding="utf-8")
        path.write_bytes(b"---\ndescription: custom task\nargument-hint: local files\n---\nmy command")
    original = path.read_bytes()
    monkeypatch.chdir(project)
    result = runner.invoke(app, ["config", "--set-interaction-lang", "zh-CN"])
    assert result.exit_code == 0, (result.output, result.exception)
    if owned:
        assert "评审缓存" in path.read_text(encoding="utf-8") and path.read_bytes() != original
    else:
        assert path.read_bytes() == original


def test_s15b_previous_caller_keeps_one_step_upgrade_and_checks_git(project, monkeypatch):
    """DEC-003 applies only to clean committed files in the previous caller."""
    import importlib.util
    import sys

    from codexspec.installations.metadata import METADATA, inspect_installation, metadata_bytes
    from codexspec.installations.render import render_installation
    from codexspec.installations.upgrade import prepare_plan

    fixture = ROOT / "tests/fixtures/installation_upgrade_v1.py"
    name = "codexspec.installations.previous_cleanup_caller"
    spec = importlib.util.spec_from_file_location(name, fixture)
    previous = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, name, previous)
    spec.loader.exec_module(previous)

    files = render_installation(project, "both", "en")
    managed = ".codexspec/scripts/commit-staged-helper.py"
    (project / managed).parent.mkdir(parents=True)
    (project / managed).write_bytes(files[managed])
    (project / METADATA).write_bytes(metadata_bytes("0.7.32", "both", "en", {managed: files[managed]}))
    targets = (SCRIPTS, PLUGIN, PLUGIN.with_name("cleanup.md"), Path(".agents/skills/codexspec-cleanup/SKILL.md"))
    unrelated = project / ".claude/commands/cleanup.md"
    for rel in (*targets, unrelated):
        path = project / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"committed project extension")
    git(project, "add", "-f", "--", ".codexspec", ".agents", ".claude")
    git(project, "commit", "-m", "test: preserve a committed extension")
    args = project, "0.7.33", "both", "en", files
    with pytest.raises(ValueError, match="unrecorded cleanup"):
        prepare_plan(*args)
    helper = project / SCRIPTS
    helper.write_bytes(b"edited after commit")
    with pytest.raises(previous.UnsafeProjectError, match="modification"):
        previous.apply_plan(previous.prepare_plan(*args))
    assert (
        helper.read_bytes() == b"edited after commit"
        and (project / PLUGIN).read_bytes() == b"committed project extension"
    )
    helper.write_bytes(b"committed project extension")
    previous.apply_plan(previous.prepare_plan(*args))
    assert inspect_installation(project).state == "consistent"
    for rel in targets:
        assert (project / rel).read_bytes() == files[rel.as_posix()]
        assert git(project, "show", "HEAD:" + rel.as_posix()).stdout == "committed project extension"
    assert unrelated.read_bytes() == b"committed project extension"


@pytest.mark.parametrize(
    ("mode", "helper", "conversion", "count"),
    [
        ("codex", SCRIPTS, False, 1),
        ("claude", SCRIPTS, False, -1),
        ("both", SCRIPTS, False, 1),
        ("claude", PLUGIN, False, -1),
        ("both", PLUGIN, False, 1),
        ("codex", SCRIPTS, True, -1),
    ],
)
def test_s15b_nonforced_refresh_checks_git_newlines(
    project, monkeypatch, initial_install, mode, helper, conversion, count
):
    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.installations.metadata import METADATA, digest

    monkeypatch.chdir(project)
    runner = CliRunner()
    args = ["init", ".", "--no-git", "--ai", mode, "--lang", "en"]
    initial_install(project, runner, [*args, "--force"])
    git(project, "config", "core.autocrlf", "false")
    name = helper.as_posix()
    policy = "text eol=crlf" if conversion else "-text"
    (project / ".gitattributes").write_bytes(f"{name} {policy}\n".encode())
    installed = project / helper
    # A recorded earlier version guarantees a refresh even with a CRLF source checkout.
    previous = b"# previously installed\nprint('previous version')\n"
    installed.write_bytes(previous)
    metadata = project / METADATA
    inventory = json.loads(metadata.read_bytes())
    inventory["files"][name] = digest(name, previous)
    metadata.write_bytes(json.dumps(inventory).encode())
    git(project, "add", "-f", ".gitattributes", name, METADATA)
    git(project, "commit", "-m", "test: record previous installation")
    if conversion:
        installed.unlink()
        git(project, "checkout", "--", name)
    else:
        installed.write_bytes(previous.replace(b"\n", b"\r\n", count))
    assert installed.read_bytes() == previous.replace(b"\n", b"\r\n", count)
    assert digest(name, installed.read_bytes()) == inventory["files"][name]
    assert bool(git(project, "status", "--porcelain", "--", name).stdout) is not conversion
    sentinel = (project / SCRIPTS).with_name("commit-staged-helper.py")
    sentinel.write_bytes(b"untouched before refusal")
    original = {p: p.read_bytes() for p in (installed, metadata, sentinel)}
    result = runner.invoke(app, args, input="n\n")
    if conversion:
        assert result.exit_code == 0, (result.output, result.exception)
        assert installed.read_bytes() == HELPER.read_bytes()
    else:
        assert all(p.read_bytes() == data for p, data in original.items())
        assert result.exit_code != 0 and "cleanup-helper.py" in result.output


@pytest.mark.parametrize("standard", [False, True])
@pytest.mark.parametrize("kind", ["symlink", "hardlink", "dangling", "regular"])
def test_s15b_cleanup_command_destination_before_any_write(tmp_path, standard, kind):
    from codexspec.commands import install_commands_to_subdir
    from tests.cleanup_support import link

    base = tmp_path.resolve()
    directory = base / (PLUGIN.parent if standard else Path("custom"))
    directory.mkdir(parents=True)
    command = directory / "cleanup.md"
    sentinel = base / "user-file"
    templates = ROOT / "templates/commands"
    if kind != "dangling":
        sentinel.write_bytes(b"unrelated")
    if kind == "regular":
        assert install_commands_to_subdir(directory, templates) == len(list(templates.glob("*.md")))
        assert command.read_text(encoding="utf-8") == (templates / command.name).read_text(encoding="utf-8")
        assert (directory / PLUGIN.name).read_bytes() == HELPER.read_bytes()
    else:
        if kind == "hardlink":
            os.link(sentinel, command)
        else:
            link(sentinel, command)
        with pytest.raises(ValueError):
            install_commands_to_subdir(directory, templates, force=kind != "dangling")
        assert list(directory.iterdir()) == [command]
        assert command.samefile(sentinel) if kind == "hardlink" else command.is_symlink()
    if kind == "dangling":
        assert not sentinel.exists()
    else:
        assert sentinel.read_bytes() == b"unrelated"


CLEANUP_SKILL = Path(".agents/skills/codexspec-cleanup/SKILL.md")


@pytest.fixture(scope="module")
def initial_install(tmp_path_factory):
    """Reuse only the pristine outputs of init, once per worker and project layout."""
    from codexspec import app

    seeds = {}

    def prepare(project, runner, args):
        # These cases start in either an empty directory or a fresh setup_repo.
        # Keep each repository, index and README local to the individual case.
        assert project == Path.cwd()
        existing = frozenset(path.name for path in project.iterdir())
        assert not existing or existing == {".git", "README.md"}
        key = (project.name, existing, tuple(args))
        if key in seeds:
            shutil.copytree(seeds[key], project, dirs_exist_ok=True)
            return

        result = runner.invoke(app, args)
        assert result.exit_code == 0, (result.output, result.exception)
        seed = tmp_path_factory.mktemp("init")
        shutil.copytree(
            project,
            seed,
            dirs_exist_ok=True,
            ignore=lambda directory, names: existing if Path(directory) == project else (),
        )
        seeds[key] = seed

    return prepare


def test_s15b_initial_install_copies_only_pristine_outputs(tmp_path, monkeypatch, initial_install):
    from typer.testing import CliRunner

    args = ["init", ".", "--no-git", "--ai", "both", "--lang", "en", "--force"]
    runner = CliRunner()

    def project(name):
        folder = tmp_path / name
        folder.mkdir()
        root = setup_repo(folder, monkeypatch)
        monkeypatch.chdir(root)
        (root / "README.md").write_text(name)
        git(root, "config", "test.owner", name)
        return root

    first = project("first")
    initial_install(first, runner, args)
    helper = (first / SCRIPTS).read_bytes()
    configuration = (first / ".codexspec/config.yml").read_bytes()
    (first / SCRIPTS).write_bytes(b"local edit")
    (first / ".codexspec/config.yml").unlink()

    second = project("second")
    monkeypatch.setattr(runner, "invoke", lambda *a, **kw: pytest.fail("unexpected second init"))
    initial_install(second, runner, args)
    assert (second / SCRIPTS).read_bytes() == helper
    assert (second / ".codexspec/config.yml").read_bytes() == configuration
    assert (second / "README.md").read_text() == "second"
    assert git(second, "config", "test.owner").stdout.strip() == "second"
    assert (first / SCRIPTS).read_bytes() == b"local edit"
    assert not (first / ".codexspec/config.yml").exists()


@pytest.mark.parametrize("staged", [False, True])
@pytest.mark.parametrize(
    ("mode", "path"),
    [
        ("codex", SCRIPTS),
        ("claude", SCRIPTS),
        ("both", SCRIPTS),
        ("codex", CLEANUP_SKILL),
        ("both", CLEANUP_SKILL),
        ("claude", PLUGIN),
        ("both", PLUGIN.with_name("cleanup.md")),
    ],
)
def test_s15b_init_preserves_tracked_deletions(project, monkeypatch, initial_install, mode, path, staged):
    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.installations.metadata import METADATA

    monkeypatch.chdir(project)
    cli = CliRunner()
    args = ["init", ".", "--no-git", "--ai", mode, "--lang", "en"]
    initial_install(project, cli, args)
    name = path.as_posix()
    git(project, "add", "-f", "--", name, METADATA)
    git(project, "commit", "-m", "test: record installed file")
    installed = project / path
    source = installed.read_bytes()
    if staged:
        git(project, "rm", "--", name)
    else:
        installed.unlink()
    sentinel = (project / SCRIPTS).with_name("commit-staged-helper.py")
    sentinel.write_bytes(b"preserve before refusal")
    records = {p: p.read_bytes() for p in (sentinel, project / METADATA)}
    before = git(project, "status", "--porcelain", "--", name).stdout
    assert before.startswith("D " if staged else " D")
    result = cli.invoke(app, args, input="n\n")
    assert not installed.exists()
    assert all(p.read_bytes() == data for p, data in records.items())
    assert git(project, "status", "--porcelain", "--", name).stdout == before
    assert result.exit_code != 0 and path.name in result.output
    approved = cli.invoke(app, [*args, "--force"])
    assert approved.exit_code == 0, (approved.output, approved.exception)
    assert installed.read_bytes() == source


@pytest.mark.skipif(os.name == "nt", reason="requires POSIX execute bits")
@pytest.mark.parametrize(
    ("policy", "committed", "working", "dirty"),
    [
        ("yes", 0o644, 0o755, True),
        ("True", 0o644, 0o744, True),
        ("on", 0o644, 0o744, True),
        ("1", 0o644, 0o744, True),
        (None, 0o644, 0o744, True),
        ("true", 0o755, 0o655, True),
        ("true", 0o644, 0o655, False),
        ("true", 0o755, 0o755, False),
        ("false", 0o644, 0o744, False),
    ],
)
def test_s15b_helper_refresh_observes_effective_git_mode(tmp_path, monkeypatch, policy, committed, working, dirty):
    import stat

    from codexspec.cleanup_runtime import install_helper
    from codexspec.installations.metadata import metadata_bytes
    from codexspec.installations.upgrade import check_cleanup_ownership

    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    project = setup_repo(tmp_path, monkeypatch)
    name = SCRIPTS.as_posix()
    helper = project / SCRIPTS
    helper.parent.mkdir(parents=True)
    old = b"# installed version\n"
    helper.write_bytes(old)
    helper.chmod(committed)
    git(project, "config", "core.filemode", "true")
    git(project, "add", "-f", "--", name)
    git(project, "commit", "-m", "test: track old helper")
    if policy is None:
        git(project, "config", "--unset", "core.filemode")
    else:
        git(project, "config", "core.filemode", policy)
    helper.chmod(working)
    assert bool(git(project, "status", "--porcelain", "--", name).stdout) is dirty
    recorded = json.loads(metadata_bytes("0.7.33", "codex", "en", {name: old}))
    files = {name: HELPER.read_bytes()}
    if dirty:
        with pytest.raises(ValueError, match="executable-mode"):
            check_cleanup_ownership(project, files, recorded, protect_edits=True)
        assert helper.read_bytes() == old
    else:
        check_cleanup_ownership(project, files, recorded, protect_edits=True)
        install_helper(helper.parent)
        assert helper.read_bytes() == files[name]
    assert stat.S_IMODE(helper.stat().st_mode) == working


@pytest.mark.parametrize("path", [CLEANUP_SKILL, PLUGIN, PLUGIN.with_name("cleanup.md"), Path("bundle/cleanup.md")])
def test_s15b_direct_install_preserves_missing_tracked_cleanup_file(repo, path):
    from codexspec.commands import install_commands_to_subdir
    from codexspec.integrations.codex import CodexIntegration

    project = repo / "nested"
    target = project / path
    target.parent.mkdir(parents=True)
    target.write_bytes(b"tracked")
    name = target.relative_to(repo).as_posix()
    git(repo, "add", "-f", "--", name)
    git(repo, "commit", "-m", "test: known destination")
    git(repo, "rm", "--", name)
    installed = ROOT / "templates/commands"
    with pytest.raises(ValueError, match="deleted"):
        if path == CLEANUP_SKILL:
            CodexIntegration().install(project, installed)
        else:
            install_commands_to_subdir(target.parent, installed)
    assert not any(item.is_file() for item in project.rglob("*"))


def test_s15b_fresh_install_with_unborn_head(project, monkeypatch):
    from typer.testing import CliRunner

    from codexspec import app

    git(project, "switch", "--orphan", "new")
    monkeypatch.chdir(project)
    result = CliRunner().invoke(app, ["init", ".", "--ai", "both", "--lang", "en", "--no-git"])
    assert result.exit_code == 0, (result.output, result.exception)
    assert all((project / path).is_file() for path in (SCRIPTS, PLUGIN, PLUGIN.with_name("cleanup.md"), CLEANUP_SKILL))


def test_s15b_explicit_force_reinstalls_removed_claude_directory(project, monkeypatch, initial_install):
    from typer.testing import CliRunner

    from codexspec import app

    monkeypatch.chdir(project)
    cli = CliRunner()
    args = ["init", ".", "--no-git", "--ai", "claude", "--lang", "en", "--force"]
    initial_install(project, cli, args)
    folder = PLUGIN.parent.as_posix()
    git(project, "add", "-f", "--", folder)
    git(project, "commit", "-m", "test: track entire command directory")
    git(project, "rm", "-r", "--", folder)
    assert not (project / folder).exists()
    result = cli.invoke(app, args)
    assert result.exit_code == 0, (result.output, result.exception)
    assert (project / PLUGIN).read_bytes() == HELPER.read_bytes()
    assert (project / PLUGIN.with_name("cleanup.md")).is_file()
    assert git(project, "diff", "--cached", "--name-only", "--", folder).stdout.strip()


@pytest.mark.parametrize(
    "variant", ["body", "header", "crlf", "empty-description", "empty-hint", "quoted", "block", "alias", "ordinary"]
)
def test_s15b_language_change_preserves_every_unrelated_command_byte(project, monkeypatch, initial_install, variant):
    import yaml
    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.worktrees import write_worktrees

    monkeypatch.chdir(project)
    runner = CliRunner()
    initial_install(project, runner, ["init", ".", "--no-git", "--ai", "claude", "--lang", "en"])
    write_worktrees(project / ".codexspec/config.yml", False)
    path = project / PLUGIN.with_name("cleanup.md")
    name = path.relative_to(project).as_posix()
    (project / ".gitattributes").write_bytes(f"{name} -text\n".encode())
    git(project, "add", "-f", "--", name, ".gitattributes")
    git(project, "commit", "-m", "test: installed command")
    description = b"description: example"
    hint = b'argument-hint: "hint"'
    custom = "project-note: 保留 # local".encode() + b"\n"
    tools = b"allowed-tools: Read\n"
    body = b"\n# Project notes\n---\ndescription: example\nargument-hint: safety\n---\nno final newline"
    if variant == "empty-description":
        description = b"description:"
    elif variant == "empty-hint":
        hint = b"argument-hint:"
    elif variant == "body":
        body = body.replace(b"notes\n", b"notes\r\n")
    elif variant == "header":
        custom = custom.replace(b"\n", b"\r\n")
    elif variant == "quoted":
        hint = b'argument-hint: "example" # user note'
    elif variant == "block":
        hint = b"argument-hint: |\n  old text\n  local hint"
    elif variant == "alias":
        custom = b"project-note: &saved original\n"
        hint = b"argument-hint: *saved"
    current = b"---\n" + description + b"\n" + custom + hint + b"\n" + tools + b"---\n" + body
    separator = b"\n"
    if variant == "crlf":
        separator = b"\r\n"
        current, custom, tools, body = (value.replace(b"\n", separator) for value in (current, custom, tools, body))
    path.write_bytes(current)
    assert git(project, "status", "--porcelain", "--", name).stdout
    result = runner.invoke(app, ["config", "--set-interaction-lang", "zh-CN"])
    assert result.exit_code == 0, result.output
    actual = path.read_bytes()
    assert actual.endswith(b"---" + separator + body)
    assert custom in actual and tools in actual
    if variant == "quoted":
        assert b" # user note\n" in actual
    header = actual.split(b"---" + separator, 2)[1]
    data = yaml.safe_load(header.decode())
    assert data["allowed-tools"] == "Read"
    assert "评审缓存" in data["description"]
    if variant == "alias":
        assert data["argument-hint"] == data["project-note"] == "original"
    else:
        assert "--feature" in data["argument-hint"] and "特性" in data["argument-hint"]


@pytest.mark.parametrize("mode, file", [("codex", CLEANUP_SKILL), ("both", SCRIPTS), ("claude", SCRIPTS)])
@pytest.mark.parametrize("outer, staged", [(False, False), (False, True), (True, False), (True, True)])
def test_s15b_nested_repository_owns_deletions(tmp_path, monkeypatch, initial_install, mode, file, outer, staged):
    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.installations.metadata import METADATA

    project = setup_repo(tmp_path, monkeypatch) if outer else tmp_path.resolve() / "plain"
    project.mkdir(exist_ok=True)
    monkeypatch.chdir(project)
    args = ["init", ".", "--no-git", "--ai", mode, "--lang", "en"]
    runner = CliRunner()
    initial_install(project, runner, args)
    owner = project / file.parts[0]
    relative = file.relative_to(file.parts[0]).as_posix()
    git(owner, "init")
    git(owner, "add", "-f", "--", relative)
    git(owner, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "nested")
    dest = project / file
    original = dest.read_bytes()
    if staged:
        git(owner, "rm", "--", relative)
    else:
        dest.unlink()
    status = git(owner, "status", "--porcelain", "--", relative).stdout
    assert status.startswith("D " if staged else " D")
    sentinel = (project / SCRIPTS).with_name("commit-staged-helper.py")
    sentinel.write_bytes(b"keep")
    metadata = (project / METADATA).read_bytes()

    refusal = runner.invoke(app, args, input="n\n")
    assert not dest.exists() and refusal.exit_code != 0
    assert git(owner, "status", "--porcelain", "--", relative).stdout == status
    assert sentinel.read_bytes() == b"keep" and (project / METADATA).read_bytes() == metadata
    assert runner.invoke(app, [*args, "--force"]).exit_code == 0
    assert dest.read_bytes() == original


@pytest.mark.parametrize(
    "auto,policies",
    [
        ("true", {"!text !eol -crlf": True, "!text eol=crlf -crlf": True, "text=unset": False, "text=other": False}),
        ("input", {"crlf=unset": False}),
        (
            "false",
            {
                "!text !eol crlf": False,
                "text=set": True,
                "crlf=set": True,
                "text=input": False,
                "text=auto eol=crlf": False,
                "text -crlf": False,
            },
        ),
    ],
)
def test_s15b_conversion_rules_match_git(project, auto, policies):
    """One real index per config, independent paths for every attribute policy."""
    from codexspec.installations.discovery import ReadOnlyGit
    from codexspec.installations.upgrade import _normalizes_crlf

    git(project, "config", "core.autocrlf", auto)
    git(project, "config", "core.attributesfile", os.devnull)
    names = {f"case-{i}.py": policy for i, policy in enumerate(policies)}
    (project / ".gitattributes").write_bytes("".join(f"{p} {v}\n" for p, v in names.items()).encode())
    for name in names:
        (project / name).write_bytes(b"print('old')\n")
    git(project, "add", "--", ".gitattributes", *names)
    for name in names:
        (project / name).write_bytes(b"print('old')\r\n")
    changed = git(project, "diff", "--no-ext-diff", "--no-textconv", "--name-only", "--", *names).stdout.splitlines()
    reader = ReadOnlyGit()
    for name, policy in names.items():
        assert (name in changed) == policies[policy], policy
        assert _normalizes_crlf(reader, project, name) is (name not in changed), policy


@pytest.mark.parametrize("mode", ["codex", "claude", "both"])
@pytest.mark.parametrize(
    "policy,auto,edited_in_git",
    [("!text !eol -crlf", "true", True), ("!text !eol crlf", "false", False)],
)
def test_s15b_effective_legacy_conversion_policy(
    project, monkeypatch, initial_install, mode, policy, auto, edited_in_git
):
    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.installations.metadata import METADATA, digest

    monkeypatch.chdir(project)
    args = ["init", ".", "--no-git", "--ai", mode, "--lang", "en"]
    runner = CliRunner()
    initial_install(project, runner, args)
    name = SCRIPTS.as_posix()
    git(project, "config", "core.autocrlf", auto)
    git(project, "config", "core.attributesfile", os.devnull)
    (project / ".gitattributes").write_bytes(f"{name} {policy}\n".encode())
    previous = b"# recorded previous version\nprint('old')\n"
    helper = project / name
    helper.write_bytes(previous)
    metadata = project / METADATA
    inventory = json.loads(metadata.read_bytes())
    inventory["files"][name] = digest(name, previous)
    metadata.write_bytes(json.dumps(inventory).encode())
    git(project, "add", "-f", name, ".gitattributes", METADATA)
    git(project, "commit", "-m", "test: legacy conversion")
    edited = previous.replace(b"\n", b"\r\n")
    helper.write_bytes(edited)
    dirty = bool(git(project, "diff", "--no-ext-diff", "--no-textconv", "--", name).stdout)
    assert dirty == edited_in_git
    git(project, "update-index", "--assume-unchanged", "--", name)
    sentinel = helper.with_name("commit-staged-helper.py")
    sentinel.write_bytes(b"keep")
    before = metadata.read_bytes()
    result = runner.invoke(app, args, input="n\n")
    if dirty:
        assert helper.read_bytes() == edited
        assert result.exit_code != 0 and sentinel.read_bytes() == b"keep" and metadata.read_bytes() == before
    else:
        assert result.exit_code == 0 and helper.read_bytes() == HELPER.read_bytes()


@pytest.mark.parametrize("when", ["before", "render", "prompt", "stable", "metadata-change"])
def test_s15b_scan_keeps_inventory_authority_through_confirmation(project, monkeypatch, when):
    from contextlib import contextmanager

    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.installations import cli
    from codexspec.installations.metadata import METADATA, metadata_bytes, read_metadata
    from codexspec.installations.upgrade import project_options

    monkeypatch.chdir(project)
    destination = project / SCRIPTS
    destination.parent.mkdir(parents=True)
    local = b"# committed project helper\n"
    destination.write_bytes(local)
    name = SCRIPTS.as_posix()
    other = ".codexspec/scripts/common.sh"
    files = {name: b"# new tool\n", other: b"common\n"}
    (project / other).write_bytes(files[other])
    (project / ".codexspec/config.yml").write_text("project: {ai: codex}\nlanguage: {interaction: en}\n")
    ai, language = project_options(project)
    metadata = project / METADATA
    version = "1.2.3"
    current = metadata_bytes(version, ai, language, files)
    unowned = metadata_bytes(version, ai, language, {other: files[other]})
    metadata.write_bytes(unowned if when in {"before", "render"} else current)
    git(project, "add", "-f", "--", name, other, METADATA, ".codexspec/config.yml")
    git(project, "commit", "-m", "test: tracked project customization")
    prompts = []

    class Release:
        version = "1.2.4" if when == "metadata-change" else "1.2.3"

        def render(self, root, *_args):
            assert root == project
            if when == "render":
                metadata.write_bytes(current)
            return files

    @contextmanager
    def acquire():
        yield Release()

    def choose(*_args, **_kwargs):
        prompts.append(True)
        if when in {"prompt", "metadata-change"}:
            metadata.write_bytes(unowned)
        return "y"

    monkeypatch.setattr(cli, "acquire_release", acquire)
    monkeypatch.setattr(cli, "is_interactive", lambda: True)
    monkeypatch.setattr(cli.Prompt, "ask", choose)
    result = CliRunner().invoke(app, ["scan", str(project), "--upgrade"])
    if when == "stable":
        assert prompts and result.exit_code == 0 and destination.read_bytes() == files[name]
        assert name in read_metadata(project)["files"]
    else:
        assert result.exit_code == 1, result.output
        assert bool(prompts) == (when in {"prompt", "metadata-change"})
        assert destination.read_bytes() == local
        assert metadata.read_bytes() == (current if when == "render" else unowned)


@pytest.mark.parametrize(
    "variant",
    ["custom", "folder", "claude", "codex", "scripts", "skill-parent", "language", "metadata", "direct", "ordinary"],
)
def test_s15b_mounted_installation_paths_rejected_before_writes(project, monkeypatch, initial_install, variant):
    from typer.testing import CliRunner

    from codexspec import app
    from codexspec import cleanup_runtime as runtime
    from codexspec.commands import install_commands_to_subdir
    from codexspec.installations.metadata import METADATA
    from codexspec.integrations.codex import CodexIntegration
    from codexspec.worktrees import write_worktrees

    monkeypatch.chdir(project)
    runner = CliRunner()
    templates = ROOT / "templates/commands"
    custom = variant in {"custom", "folder", "ordinary"}
    codex = variant in {"codex", "direct", "skill-parent"}
    command = CLEANUP_SKILL if codex else SCRIPTS if variant == "scripts" else PLUGIN.with_name("cleanup.md")
    path = project / "custom/cleanup.md" if custom else project / command
    args = ["init", ".", "--no-git", "--ai", "codex" if codex else "claude", "--lang", "en", "--force"]
    if custom:
        path.parent.mkdir(parents=True)
    else:
        initial_install(project, runner, args)
        write_worktrees(project / ".codexspec/config.yml", False)
    original = b"---\ndescription: local\nargument-hint: local\n---\nprivate\n"
    path.write_bytes(original)
    assert path.stat().st_nlink == 1
    sentinel = (project / SCRIPTS).with_name("commit-staged-helper.py")
    if not custom:
        sentinel.write_bytes(b"keep")
    metadata = project / METADATA
    record = metadata.read_bytes() if not custom else None
    point = {"folder": path.parent, "skill-parent": project / ".agents", "metadata": metadata}.get(variant, path)
    monkeypatch.setattr(runtime, "mounts", lambda: set() if variant == "ordinary" else {point})

    if variant == "ordinary":
        assert install_commands_to_subdir(path.parent, templates, force=True)
        assert path.read_bytes() != original
        return
    if custom:
        with pytest.raises(ValueError):
            install_commands_to_subdir(path.parent, templates, force=True)
        assert list(path.parent.iterdir()) == [path]
    elif variant == "direct":
        with pytest.raises(ValueError):
            CodexIntegration().install(project, templates, force=True)
    elif variant == "language":
        assert runner.invoke(app, ["config", "--set-interaction-lang", "zh-CN"]).exit_code == 0
    else:
        result = runner.invoke(app, args)
        assert result.exit_code != 0
    assert path.read_bytes() == original
    if not custom:
        assert sentinel.read_bytes() == b"keep"
        assert metadata.read_bytes() == record


@pytest.mark.parametrize("stage", ["staged", "unstaged", "late", "new"])
def test_s15b_upgrade_rechecks_the_owner_of_absent_cleanup_files(project, stage):
    from codexspec.installations.metadata import METADATA, metadata_bytes
    from codexspec.installations.upgrade import UnsafeProjectError, apply_plan, preflight, prepare_plan

    name = CLEANUP_SKILL.as_posix()
    file = project / name
    desired = {name: b"new command"}
    metadata = project / METADATA
    metadata.parent.mkdir(exist_ok=True)
    metadata.write_bytes(metadata_bytes("1.0.0", "codex", "en", desired))
    git(project, "add", "-f", "--", METADATA)
    git(project, "commit", "-m", "test: existing installation")
    file.parent.mkdir(parents=True)
    nested = project / ".agents"
    git(nested, "init")

    def remove_tracked():
        local = file.relative_to(nested).as_posix()
        file.write_bytes(b"recorded")
        git(nested, "add", "-f", "--", local)
        git(nested, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "owned")
        if stage == "staged":
            git(nested, "rm", "--", local)
        else:
            file.unlink()

    if stage in {"staged", "unstaged"}:
        remove_tracked()
    plan = prepare_plan(project, "1.0.0", "codex", "en", desired)
    if stage == "late":
        preflight(plan)
        remove_tracked()
    if stage == "new":
        apply_plan(plan)
        assert file.read_bytes() == desired[name]
    else:
        with pytest.raises(UnsafeProjectError, match="deleted"):
            apply_plan(plan)
        assert not file.exists()


@pytest.mark.parametrize("nested", [SCRIPTS, PLUGIN])
@pytest.mark.parametrize("change", ["staged", "unstaged", "mode", "converted", "clean"])
def test_s15b_nested_existing_helper_checks_its_own_index(tmp_path, monkeypatch, nested, change):
    from codexspec.installations.metadata import metadata_bytes
    from codexspec.installations.upgrade import check_cleanup_ownership

    if change == "mode" and os.name == "nt":
        pytest.skip("POSIX mode bits")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    project = tmp_path.resolve() / "standalone"
    helper = project / nested
    owner = project / nested.parts[0]
    helper.parent.mkdir(parents=True)
    name = nested.as_posix()
    local = nested.relative_to(nested.parts[0]).as_posix()
    git(owner, "init")
    git(owner, "config", "core.filemode", "true")
    git(owner, "config", "core.autocrlf", "false")
    previous = b"# old version\n"
    helper.write_bytes(previous if change != "unstaged" else b"# another committed version\n")
    (owner / ".gitattributes").write_text(f"{local} text eol=crlf\n", encoding="utf-8")
    git(owner, "add", "-f", "--", local, ".gitattributes")
    git(owner, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "nested")
    if change == "staged":
        helper.write_bytes(b"# staged\n")
        git(owner, "add", "-f", "--", local)
    if change in {"unstaged", "staged"}:
        helper.write_bytes(previous)
    elif change == "mode":
        helper.chmod(0o755)
    elif change == "converted":
        helper.write_bytes(previous.replace(b"\n", b"\r\n"))
    before = helper.read_bytes()
    dirty = any(
        git(owner, "diff", *args, "--no-ext-diff", "--no-textconv", "--", local).stdout for args in ([], ["--cached"])
    )
    assert dirty == (change in {"staged", "unstaged", "mode"})
    recorded = json.loads(metadata_bytes("0.7.33", "both", "en", {name: previous}))
    files = {name: HELPER.read_bytes()}
    if dirty:
        with pytest.raises(ValueError, match="modification"):
            check_cleanup_ownership(project, files, recorded, protect_edits=True)
    else:
        check_cleanup_ownership(project, files, recorded, protect_edits=True)
    assert helper.read_bytes() == before


@pytest.mark.parametrize("change", ["created", "modified", "deleted", "manifest", "stable"])
def test_s15b_init_revalidates_cleanup_after_command_confirmation(project, monkeypatch, initial_install, change):
    from typer.testing import CliRunner

    from codexspec import Confirm, app
    from codexspec.installations.metadata import METADATA

    monkeypatch.chdir(project)
    runner = CliRunner()
    args = ["init", ".", "--no-git", "--ai", "claude", "--lang", "en"]
    initial_install(project, runner, args)
    manifest = project / METADATA
    command = project / PLUGIN.with_name("cleanup.md")
    helper = project / PLUGIN
    if change == "created":
        command.unlink()
        record = json.loads(manifest.read_bytes())
        del record["files"][command.relative_to(project).as_posix()]
        manifest.write_text(json.dumps(record), encoding="utf-8")
    observed = {}

    def confirm(*_args, **_kwargs):
        assert not observed
        if change in {"created", "modified"}:
            command.write_bytes(b"# late project edit\n")
        elif change == "deleted":
            helper.unlink()
        elif change == "manifest":
            command.write_bytes(b"# now project-owned\n")
            record = json.loads(manifest.read_bytes())
            del record["files"][command.relative_to(project).as_posix()]
            manifest.write_text(json.dumps(record), encoding="utf-8")
        for path in (manifest, command, helper):
            observed[path] = path.read_bytes() if path.exists() else None
        return True

    monkeypatch.setattr(Confirm, "ask", confirm)
    result = runner.invoke(app, args)
    assert observed, (result.output, result.exception)
    if change == "stable":
        assert result.exit_code == 0, (result.output, result.exception)
    else:
        for path, expected in observed.items():
            assert (path.read_bytes() if path.exists() else None) == expected
        assert result.exit_code != 0 and "changed" in result.output


@pytest.mark.parametrize("change", ["body", "header", "stage-only", "unaltered-version"])
def test_s15b_reinit_keeps_existing_local_cleanup_command(project, monkeypatch, initial_install, change):
    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.installations.metadata import METADATA, digest

    monkeypatch.chdir(project)
    runner = CliRunner()
    args = ["init", ".", "--no-git", "--ai", "claude", "--lang", "en"]
    initial_install(project, runner, args)
    path = project / PLUGIN.with_name("cleanup.md")
    name = path.relative_to(project).as_posix()
    current = path.read_bytes()
    previous = current + b"\nold version\n"
    path.write_bytes(previous)
    metadata = project / METADATA
    record = json.loads(metadata.read_bytes())
    record["files"][name] = digest(name, previous)
    metadata.write_text(json.dumps(record), encoding="utf-8")
    git(project, "add", "-f", "--", name, METADATA)
    git(project, "commit", "-m", "previous installation")
    if change == "stage-only":
        path.write_bytes(b"staged edits")
        git(project, "add", "--", name)
        path.write_bytes(previous)
    elif change == "body":
        path.write_bytes(previous + b"local additions\n")
    elif change == "header":
        path.write_bytes(previous.replace(b"description:", b"allowed-tools: Read\ndescription:", 1))
    before = path.read_bytes()
    previous_metadata = metadata.read_bytes()
    result = runner.invoke(app, args, input="y\n")
    if change == "unaltered-version":
        assert result.exit_code == 0 and path.read_bytes() == current
        return
    assert path.read_bytes() == before and metadata.read_bytes() == previous_metadata
    assert result.exit_code != 0 and "cleanup.md" in result.output
    assert runner.invoke(app, [*args, "--force"]).exit_code == 0 and path.read_bytes() == current


@pytest.mark.parametrize("host, target", [("Linux", "win32"), ("Darwin", "linux")])
def test_s15b_mount_checks_use_actual_host_when_rendering_scripts(tmp_path, monkeypatch, host, target):
    import platform

    from codexspec import cleanup_runtime as runtime

    directory = tmp_path.resolve() / "tools"
    directory.mkdir()
    helper = directory / "cleanup-helper.py"
    helper.write_bytes(b"unchanged")
    real_read = Path.read_bytes

    def unavailable(path):
        if path == Path("/proc/self/mountinfo"):
            raise PermissionError("mount information unavailable")
        return real_read(path)

    monkeypatch.setattr(platform, "system", lambda: host)
    monkeypatch.setattr(runtime.sys, "platform", target)
    monkeypatch.setattr(Path, "read_bytes", unavailable)
    if host == "Linux":
        with pytest.raises(PermissionError, match="mount information unavailable"):
            runtime.install_helper(directory)
        assert helper.read_bytes() == b"unchanged"
    else:
        assert runtime.install_helper(directory) == helper and helper.read_bytes() == HELPER.read_bytes()


@pytest.mark.parametrize(
    "when",
    ["stable", "same", "new", "last", "auto", "retired", "staged-record", "staged-helper", "config", "published"],
)
def test_s15b_upgrade_preserves_ownership_between_atomic_writes(project, monkeypatch, when):
    from contextlib import contextmanager

    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.installations import cli, upgrade
    from codexspec.installations.metadata import METADATA, metadata_bytes

    monkeypatch.chdir(project)
    helper = project / SCRIPTS
    helper.parent.mkdir(parents=True)
    local = b"# clean committed helper\n"
    helper.write_bytes(local)
    name = SCRIPTS.as_posix()
    other = ".codexspec/scripts/common.sh"
    (project / other).write_bytes(b"earlier output\n")
    files = {other: b"new script\n", name: b"new helper\n"}
    config = project / ".codexspec/config.yml"
    config.write_text("project: {ai: codex}\nlanguage: {interaction: en}\n")
    metadata = project / METADATA
    record = metadata_bytes("1.2.3", "codex", "en", files)
    unowned = metadata_bytes("1.2.3", "codex", "en", {other: files[other]})
    metadata.write_bytes(record)
    git(project, "add", "-f", "--", other, name, METADATA, ".codexspec/config.yml")
    git(project, "commit", "-m", "test: installed project")

    class Release:
        version = "1.2.4" if when in {"new", "retired", "published"} else "1.2.3"

        def render(self, *_args):
            return {other: files[other]} if when == "retired" else files

    @contextmanager
    def acquire():
        yield Release()

    write = upgrade.atomic_write
    writes = []

    def after(path, *args, **kwargs):
        write(path, *args, **kwargs)
        writes.append(path)
        target = {"last": helper, "published": metadata}.get(when, project / other)
        if path != target or when == "stable":
            return
        if when in {"staged-record", "staged-helper"}:
            changed = metadata if when == "staged-record" else helper
            saved = changed.read_bytes()
            changed.write_bytes(unowned if changed == metadata else b"# staged\n")
            git(project, "add", "-f", "--", changed.relative_to(project).as_posix())
            changed.write_bytes(saved)
        elif when == "config":
            config.write_text("project: {ai: claude}\n")
        else:
            metadata.write_bytes(unowned)

    monkeypatch.setattr(cli, "acquire_release", acquire)
    monkeypatch.setattr(cli, "is_interactive", lambda: True)
    monkeypatch.setattr(cli.Prompt, "ask", lambda *_a, **_kw: "y")
    monkeypatch.setattr(upgrade, "atomic_write", after)
    args = ["scan", str(project), "--upgrade"]
    result = CliRunner().invoke(app, [*args, "--yes"] if when == "auto" else args)

    assert writes and writes[0] == project / other and (project / other).read_bytes() == files[other]
    if when == "stable":
        assert result.exit_code == 0 and helper.read_bytes() == files[name] and metadata.read_bytes() == record
        return
    if when in {"last", "published"}:
        assert helper.read_bytes() == files[name]
    else:
        assert helper.exists() and helper.read_bytes() == local
        assert writes == [project / other]
    assert result.exit_code == 1 and "partial" in result.output.lower(), result.output
    assert metadata.read_bytes() == (record if when in {"staged-record", "staged-helper", "config"} else unowned)


@pytest.mark.parametrize(
    "path", [PLUGIN, PLUGIN.with_name("cleanup.md"), Path("tools/bundle/cleanup.md"), CLEANUP_SKILL]
)
@pytest.mark.parametrize("case", ["staged", "unstaged", "fresh", "force"])
def test_s15b_enclosing_repository_behind_nested_installation(repo, path, case):
    from codexspec.commands import install_commands_to_subdir
    from codexspec.integrations.codex import CodexIntegration

    project = repo / "nested"
    target = project / path
    target.parent.mkdir(parents=True)
    name = target.relative_to(repo).as_posix()
    if case != "fresh":
        target.write_bytes(b"outer checkout\n")
        git(repo, "add", "-f", "--", name)
        git(repo, "commit", "-m", "test: tracked by the outer checkout")
        if case == "staged":
            git(repo, "rm", "--", name)
        else:
            target.unlink()
        target.parent.mkdir(parents=True, exist_ok=True)
    git(project if path == CLEANUP_SKILL else project / path.parts[0], "init")
    templates = ROOT / "templates/commands"

    def install():
        if path == CLEANUP_SKILL:
            return CodexIntegration().install(project, templates, force=case == "force")
        return install_commands_to_subdir(target.parent, templates, force=case == "force")

    if case in {"force", "fresh"}:
        assert install() > 0 and target.is_file()
    else:
        status = git(repo, "status", "--porcelain", "--", name).stdout
        assert status.startswith("D " if case == "staged" else " D")
        with pytest.raises(ValueError, match="deleted"):
            install()
        assert not target.exists() and not list(target.parent.glob("*.md"))
        assert git(repo, "status", "--porcelain", "--", name).stdout == status


@pytest.mark.parametrize("case", ["staged", "unstaged", "deleted-index", "clean", "independent", "gitlink"])
def test_s15b_recorded_helper_checks_additional_enclosing_owner(repo, case):
    from codexspec.installations.metadata import digest
    from codexspec.installations.upgrade import check_cleanup_ownership

    outer = repo
    project = outer / "inner"
    helper = project / SCRIPTS
    helper.parent.mkdir(parents=True)
    name = SCRIPTS.as_posix()
    relative = helper.relative_to(outer).as_posix()
    previous = b"# installed\n"
    if case not in {"independent", "gitlink"}:
        helper.write_bytes(b"outer version\n" if case == "unstaged" else previous)
        git(outer, "add", "-f", "--", relative)
        git(outer, "commit", "-m", "test: outer project")
        if case == "staged":
            helper.write_bytes(b"outer staged\n")
            git(outer, "add", "-f", "--", relative)
        if case == "deleted-index":
            git(outer, "rm", "--cached", "--", relative)
    git(project, "init")
    helper.write_bytes(previous)
    git(project, "add", "-f", "--", name)
    git(project, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "test: inner")
    if case == "gitlink":
        git(outer, "add", "--", "inner")
        git(outer, "commit", "-m", "test: nested project")
    inventory = {"files": {name: digest(name, previous)}}
    files = {name: HELPER.read_bytes()}
    if case in {"staged", "unstaged", "deleted-index"}:
        with pytest.raises(ValueError, match="modification"):
            check_cleanup_ownership(project, files, inventory, protect_edits=True)
    else:
        check_cleanup_ownership(project, files, inventory, protect_edits=True)
    assert helper.read_bytes() == previous


@pytest.mark.parametrize("style", ["|", ">-", "|+", "|2", ">2-", ">+2", "empty", "absent", "quoted"])
@pytest.mark.parametrize("command", ["cleanup", "review-code"])
def test_s15b_language_preserves_yaml_header_notes(tmp_path, style, command):
    import yaml

    from codexspec.commands.installer import update_installed_command_frontmatter
    from codexspec.installations.metadata import METADATA, metadata_bytes

    project = tmp_path.resolve()
    path = project / PLUGIN.with_name(command + ".md")
    path.parent.mkdir(parents=True)
    comment = "    # local note  保留  "
    value = {
        "empty": "| # keep empty\r\n",
        "absent": comment + "\r\n",
        "quoted": "'label'" + comment + "\r\n",
    }.get(style, style + comment + "\r\n    value\n")
    tools = "  allowed-tools: Read  # limit\n"
    custom = "  project-note: &saved local\r\n  mention: *saved\n"
    separator = "" if style == "absent" else " "
    header = '  "description":' + separator + value + tools + "  'argument-hint':" + separator + value + custom
    assert yaml.safe_load(header)["allowed-tools"] == "Read"
    body = b"\r\n# Project text\n---\ndescription: local\n"
    path.write_bytes(b"---\r\n" + header.encode() + b"---\r\n" + body)
    record = project / METADATA
    record.parent.mkdir(parents=True)
    name = path.relative_to(project).as_posix()
    record.write_bytes(metadata_bytes("1.0", "claude", "en", {name: path.read_bytes()}))

    refresh = update_installed_command_frontmatter
    assert refresh(path.parent, ROOT / "templates/commands", "zh-CN") == 1
    data = path.read_bytes()
    note = " # keep empty" if style == "empty" else comment
    assert data.count((note + "\r\n").encode()) == 2
    assert data.endswith(b"---\r\n" + body)
    assert custom.encode() in data and tools.encode() in data
    fields = yaml.safe_load(data.split(b"---\r\n", 2)[1])
    assert fields["allowed-tools"] == "Read" and fields["mention"] == "local"
    assert ("评审" if command == "cleanup" else "审查") in fields["description"]
    assert "local note" not in fields["argument-hint"]
    assert ("--feature" if command == "cleanup" else "--audit") in fields["argument-hint"]
    assert refresh(path.parent, ROOT / "templates/commands", "zh-CN") == 0
    assert path.read_bytes() == data


@pytest.mark.parametrize(
    "case",
    [
        "hard",
        "owned-hard",
        "link",
        "owned-link",
        "mount",
        "mounted-parent",
        "parent-link",
        "late-link",
        "late-edit",
        "direct",
        "separate",
    ],
)
def test_s15b_language_checks_every_physical_command_output(project, monkeypatch, initial_install, case):
    from typer.testing import CliRunner

    from codexspec import app, cleanup_runtime
    from codexspec.commands import installer
    from codexspec.installations.metadata import METADATA
    from codexspec.worktrees import write_worktrees
    from tests.cleanup_support import link

    monkeypatch.chdir(project)
    runner = CliRunner()
    initial_install(project, runner, ["init", ".", "--no-git", "--ai", "claude", "--lang", "en"])
    write_worktrees(project / ".codexspec/config.yml", False)
    folder = (project / PLUGIN).parent
    target = folder / "cleanup.md"
    alias = folder / "review-code.md"
    control = folder / "constitution.md"
    control_before = control.read_bytes()
    text = b'---\n"description": "private project command"\nallowed-tools: Read\n---\nlocal body'
    target.write_bytes(text)
    if not case.startswith("owned-"):
        metadata = project / METADATA
        entries = json.loads(metadata.read_bytes())
        del entries["files"][target.relative_to(project).as_posix()]
        metadata.write_text(json.dumps(entries))
    alias.unlink()
    if case in {"hard", "owned-hard", "direct"}:
        os.link(target, alias)
    elif case in {"link", "owned-link"}:
        link(target, alias)
    else:
        alias.write_bytes(text)
    if case == "parent-link":
        elsewhere = project.parent / "elsewhere"
        folder.rename(elsewhere)
        link(elsewhere, folder)
    if case in {"mount", "mounted-parent"}:
        mount = alias if case == "mount" else project / ".claude"
        monkeypatch.setattr(cleanup_runtime, "mounts", lambda: {mount})
    saved = b"late project text"
    if case in {"late-link", "late-edit"}:
        refresh = installer._refresh_command_fields

        def during_render(content, rendered):
            value = refresh(content, rendered)
            if content == text.decode() and "--audit" in rendered:
                if case == "late-link":
                    alias.unlink()
                    link(target, alias)
                else:
                    alias.write_bytes(saved)
            return value

        monkeypatch.setattr(installer, "_refresh_command_fields", during_render)

    if case == "direct":
        assert installer.update_installed_command_frontmatter(folder, ROOT / "templates/commands", "zh-CN") > 0
    else:
        result = runner.invoke(app, ["config", "--set-interaction-lang", "zh-CN"])
        assert result.exit_code == 0, (result.output, result.exception)

    if case == "owned-link":
        content = target.read_text(encoding="utf-8")
        assert "评审缓存" in content and "--audit" not in content
    else:
        assert target.read_bytes() == text
        if case == "separate":
            assert "--audit" in alias.read_text(encoding="utf-8")
        else:
            assert alias.read_bytes() == (saved if case == "late-edit" else text)
    assert (control.read_bytes() == control_before) == (case in {"parent-link", "mounted-parent"})


@pytest.mark.parametrize(
    "case", ["helper", "command", "foreign", "hard", "mounted", "commit-helper", "hook", "hook-dir", "ordinary"]
)
def test_s15b_custom_bundle_preflights_siblings_and_companions(project, monkeypatch, case):
    from codexspec import cleanup_runtime
    from codexspec.commands import install_commands_to_subdir
    from tests.cleanup_support import link

    folder = project / "custom"
    folder.mkdir()
    templates = ROOT / "templates/commands"
    alias = folder / "review-code.md"
    command = folder / "cleanup.md"
    helper = folder / "cleanup-helper.py"
    outside = project.parent / "user-data"
    outside.write_bytes(b"keep")
    if case in {"helper", "command", "foreign"}:
        link({"helper": helper, "command": command, "foreign": outside}[case], alias)
    elif case == "hard":
        os.link(outside, alias)
    elif case == "mounted":
        alias.write_bytes(b"keep")
        monkeypatch.setattr(cleanup_runtime, "mounts", lambda: {alias})
    elif case == "commit-helper":
        link(helper, folder / "commit-staged-helper.py")
    elif case == "hook":
        (folder / "hooks").mkdir()
        link(helper, folder / "hooks/hooks.json")
    elif case == "hook-dir":
        other = project.parent / "hooks"
        other.mkdir()
        link(other, folder / "hooks")

    if case == "ordinary":
        assert install_commands_to_subdir(folder, templates, force=True) == len(list(templates.glob("*.md")))
        assert helper.read_bytes() == HELPER.read_bytes()
        for path in (command, alias):
            assert path.read_text() == (templates / path.name).read_text()
        return
    before = set(folder.rglob("*"))
    with pytest.raises(ValueError):
        install_commands_to_subdir(folder, templates, force=True)
    assert set(folder.rglob("*")) == before and not command.exists() and not helper.exists()
    assert outside.read_bytes() == b"keep"
    if case == "mounted":
        assert alias.read_bytes() == b"keep"


def _late_install_change(path, change, project):
    from codexspec.installations.metadata import METADATA

    if change in {"edit", "create"}:
        path.write_bytes(b"# saved during installation\n")
    elif change == "remove":
        path.unlink()
    elif change == "crlf":
        path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    elif change == "ownership":
        record = project / METADATA
        contents = json.loads(record.read_bytes())
        del contents["files"][path.relative_to(project).as_posix()]
        record.write_text(json.dumps(contents))
    elif change == "staged":
        before = path.read_bytes()
        path.write_bytes(b"# new staged content\n")
        git(project, "add", "-f", "--", path.relative_to(project).as_posix())
        path.write_bytes(before)
    else:
        assert change == "stable"


def _install_bytes(path):
    return path.read_bytes() if path.is_file() else None


@pytest.mark.parametrize("host", ["claude", "codex", "both"])
@pytest.mark.parametrize("change", ["edit", "create", "remove", "crlf", "ownership", "staged", "stable"])
def test_s15b_recheck_shared_helper_after_previous_script(project, monkeypatch, initial_install, host, change):
    from typer.testing import CliRunner

    from codexspec import Confirm, app, commit_runtime
    from codexspec.installations.metadata import METADATA, digest

    monkeypatch.chdir(project)
    path = project / SCRIPTS
    metadata = project / METADATA
    runner = CliRunner()
    args = ["init", ".", "--no-git", "--ai", host, "--lang", "en"]
    if change != "create":
        initial_install(project, runner, args)
    if change in {"ownership", "staged", "stable"}:
        name = SCRIPTS.as_posix()
        path.write_bytes(b"# previous tool version\n")
        record = json.loads(metadata.read_bytes())
        record["files"][name] = digest(name, path.read_bytes())
        metadata.write_text(json.dumps(record))
        git(project, "add", "-f", "--", name, METADATA)
        git(project, "commit", "-m", "test: installed previous helper")
    install = commit_runtime.install_helper
    observed = []

    def after_prior_script(folder):
        result = install(folder)
        if folder.resolve() == path.parent:
            _late_install_change(path, change, project)
            observed.append((_install_bytes(path), _install_bytes(metadata)))
        return result

    monkeypatch.setattr(commit_runtime, "install_helper", after_prior_script)
    monkeypatch.setattr(Confirm, "ask", lambda *_a, **_kw: True)
    result = runner.invoke(app, args)
    assert len(observed) == 1, (result.output, result.exception)
    if change == "stable":
        assert result.exit_code == 0 and path.read_bytes() == HELPER.read_bytes()
    else:
        assert (_install_bytes(path), _install_bytes(metadata)) == observed[0]
        assert result.exit_code == 1
        assert ("installation.json" if change == "ownership" else "cleanup-helper.py") in result.output


@pytest.mark.parametrize("caller", ["standard", "custom", "approved"])
@pytest.mark.parametrize("change", ["edit", "create", "remove", "stable"])
def test_s15b_recheck_plugin_helper_after_retirement(project, monkeypatch, initial_install, caller, change):
    from typer.testing import CliRunner

    from codexspec import Confirm, app
    from codexspec.commands import install_commands_to_subdir
    from codexspec.installations import retirement
    from codexspec.installations.metadata import METADATA

    monkeypatch.chdir(project)
    path = project / ("custom/cleanup-helper.py" if caller == "custom" else PLUGIN)
    templates = ROOT / "templates/commands"
    runner = CliRunner()
    args = ["init", ".", "--no-git", "--ai", "claude", "--lang", "en"]
    metadata = project / METADATA
    if caller == "approved":
        initial_install(project, runner, args)
        if change == "create":
            path.unlink()
            record = json.loads(metadata.read_bytes())
            del record["files"][PLUGIN.as_posix()]
            metadata.write_text(json.dumps(record))
    elif change != "create":
        assert install_commands_to_subdir(path.parent, templates) > 0
    else:
        path.parent.mkdir(parents=True)
    original = retirement.retire_claude_entry
    observed = []

    def after_retirement(folder, source):
        original(folder, source)
        if folder.resolve() == path.parent:
            _late_install_change(path, change, project)
            observed.append((_install_bytes(path), _install_bytes(metadata)))

    monkeypatch.setattr(retirement, "retire_claude_entry", after_retirement)
    monkeypatch.setattr(Confirm, "ask", lambda *_a, **_kw: True)
    if caller == "approved":
        result = runner.invoke(app, args)
        assert result.exit_code == (0 if change == "stable" else 1), (result.output, result.exception)
        if change != "stable":
            assert "cleanup-helper.py" in result.output
    elif change == "stable":
        assert install_commands_to_subdir(path.parent, templates) == 0
    else:
        with pytest.raises(ValueError, match="cleanup-helper.py"):
            install_commands_to_subdir(path.parent, templates)
    assert observed == [(_install_bytes(path), _install_bytes(metadata))]


@pytest.mark.parametrize("host", ["claude", "codex"])
@pytest.mark.parametrize("caller", ["direct", "approved"])
@pytest.mark.parametrize("change", ["edit", "remove", "stable", "ownership"])
def test_s15b_keep_command_saved_after_retirement(project, monkeypatch, initial_install, host, caller, change):
    from typer.testing import CliRunner

    from codexspec import Confirm, app
    from codexspec.commands import install_commands_to_subdir
    from codexspec.installations import retirement
    from codexspec.installations.metadata import METADATA
    from codexspec.integrations.codex import CodexIntegration

    monkeypatch.chdir(project)
    templates = ROOT / "templates/commands"
    runner = CliRunner()
    args = ["init", ".", "--no-git", "--ai", host, "--lang", "en"]
    initial_install(project, runner, args)
    claude = host == "claude"
    name = PLUGIN.with_name("cleanup.md") if claude else CLEANUP_SKILL
    path = project / name
    metadata = project / METADATA
    git(project, "add", "-f", "--", name.as_posix(), METADATA)
    git(project, "commit", "-m", "test: installed command")
    method = "retire_claude_entry" if claude else "retire_entries"
    original = getattr(retirement, method)
    observed = []

    def after_retirement(folder, *args, **kwargs):
        original(folder, *args, **kwargs)
        if folder.resolve() == (path.parent if claude else project):
            _late_install_change(path, change, project)
            observed.append((_install_bytes(path), _install_bytes(metadata)))

    monkeypatch.setattr(retirement, method, after_retirement)
    monkeypatch.setattr(Confirm, "ask", lambda *_a, **_kw: True)
    if caller == "approved":
        result = runner.invoke(app, args)
        assert result.exit_code == (0 if change == "stable" else 1), (result.output, result.exception)
    else:

        def install():
            if claude:
                return install_commands_to_subdir(path.parent, templates)
            return CodexIntegration().install(project, templates)

        if change == "stable":
            assert install() == 0
        else:
            with pytest.raises(ValueError, match="changed"):
                install()
    assert observed == [(_install_bytes(path), _install_bytes(metadata))]


@pytest.mark.parametrize("name", [SCRIPTS, PLUGIN, PLUGIN.with_name("cleanup.md"), CLEANUP_SKILL])
def test_s15b_install_keeps_save_while_preparing_replacement(project, monkeypatch, initial_install, name):
    from typer.testing import CliRunner

    from codexspec import app, cleanup_runtime
    from codexspec.installations.metadata import METADATA

    monkeypatch.chdir(project)
    target = project / name
    metadata = project / METADATA
    saved = b"# concurrent project save\n"
    observed = []
    real_create = cleanup_runtime.create_control
    runner = CliRunner()
    args = ["init", ".", "--ai", "both", "--no-git", "--lang", "en"]
    if name.suffix == ".py":
        from codexspec.installations.metadata import digest

        initial_install(project, runner, args)
        target.write_bytes(b"# prior version\n")
        prior = json.loads(metadata.read_bytes())
        prior["files"][name.as_posix()] = digest(name.as_posix(), target.read_bytes())
        metadata.write_text(json.dumps(prior))
        git(project, "add", "-f", "--", name.as_posix(), METADATA)
        git(project, "commit", "-m", "test: earlier tool")
    before = _install_bytes(metadata)

    def save():
        if not observed:
            target.write_bytes(saved)
            observed.append(target)

    def create(path, *args, **kwargs):
        real_create(path, *args, **kwargs)
        if name.suffix == ".py" and path.parent == target.parent and path.read_bytes() == HELPER.read_bytes():
            save()

    monkeypatch.setattr(cleanup_runtime, "create_control", create)
    if name.suffix == ".md":
        # Simulate a separate editor saving after rendering the target.
        from codexspec.commands import installer
        from codexspec.integrations import codex

        module = installer if name != CLEANUP_SKILL else codex
        translate = module.translate_template_frontmatter

        def during_translation(content, command, *args, **kwargs):
            rendered = translate(content, command, *args, **kwargs)
            if command == "cleanup" and (project / SCRIPTS).is_file():
                target.parent.mkdir(parents=True, exist_ok=True)
                save()
            return rendered

        monkeypatch.setattr(module, "translate_template_frontmatter", during_translation)

    result = runner.invoke(app, args, input="y\n")
    assert observed == [target] and target.read_bytes() == saved
    assert _install_bytes(metadata) == before and result.exit_code == 1


@pytest.mark.parametrize("change", ["payload", "ownership", "record", "late-output", "stable"])
def test_s15b_upgrade_checks_staged_replacement_before_publishing(project, monkeypatch, change):
    from codexspec.installations.metadata import METADATA, metadata_bytes
    from codexspec.installations.upgrade import apply_plan, prepare_plan

    helper = project / SCRIPTS
    helper.parent.mkdir(parents=True)
    name = SCRIPTS.as_posix()
    original = b"previous helper\n"
    saved = b"concurrent save\n"
    helper.write_bytes(original)
    metadata = project / METADATA
    current = metadata_bytes("1.0", "codex", "en", {name: original})
    unowned = metadata_bytes("1.0", "codex", "en", {".codexspec/scripts/common.sh": b"common\n"})
    metadata.write_bytes(current)
    git(project, "add", "-f", "--", name, METADATA)
    git(project, "commit", "-m", "test: installed")
    plan = prepare_plan(project, "1.1", "codex", "en", {name: b"target\n"})
    original_chmod = os.chmod
    observed = []

    def chmod(path, *args, **kwargs):
        original_chmod(path, *args, **kwargs)
        parent = metadata.parent if change in {"record", "late-output"} else helper.parent
        if (
            not isinstance(path, int)
            and Path(path).name.startswith(".codexspec-install-")
            and Path(path).parent == parent
        ):
            if change in {"payload", "late-output"}:
                helper.write_bytes(saved)
            elif change in {"record", "ownership"}:
                metadata.write_bytes(unowned)
            observed.append((helper.read_bytes(), metadata.read_bytes()))

    monkeypatch.setattr(os, "chmod", chmod)
    if change == "stable":
        apply_plan(plan)
        assert len(observed) == 1 and helper.read_bytes() == b"target\n" and metadata.read_bytes() != current
    else:
        with pytest.raises((ValueError, RuntimeError)):
            apply_plan(plan)
        assert observed == [(helper.read_bytes(), metadata.read_bytes())]
    assert not list(project.rglob(".codexspec-install-*"))


@pytest.mark.parametrize("case", ["sibling", "context", "late-sibling", "late-context", "mount", "stable"])
def test_s15b_codex_secondary_outputs_respect_cleanup_destination(project, monkeypatch, case):
    from codexspec import cleanup_runtime
    from codexspec.installations import retirement
    from codexspec.integrations.codex import CodexIntegration
    from tests.cleanup_support import link

    templates = ROOT / "templates/commands"
    target = project / CLEANUP_SKILL
    sibling = project / ".agents/skills/codexspec-review-code/SKILL.md"
    output = project / "AGENTS.md" if "context" in case else sibling
    target.parent.mkdir(parents=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    if case.startswith("late-"):
        retire = retirement.retire_entries

        def after(*args, **kwargs):
            retire(*args, **kwargs)
            link(target, output)

        monkeypatch.setattr(retirement, "retire_entries", after)
    elif case == "mount":
        sibling.write_bytes(b"foreign\n")
        monkeypatch.setattr(cleanup_runtime, "mounts", lambda: {sibling})
    elif case != "stable":
        link(target, output)

    codex = CodexIntegration()
    if case == "stable":
        assert codex.install(project, templates, force=True) > 0
        assert target.read_text().startswith("---\nname: codexspec:cleanup\n")
        assert sibling.read_text().startswith("---\nname: codexspec:review-code\n")
    else:
        with pytest.raises(ValueError):
            codex.install(project, templates, force=True)
        if case == "mount":
            assert sibling.read_bytes() == b"foreign\n"
        else:
            assert output.is_symlink()
        if not case.startswith("late-"):
            assert not target.exists()
        elif target.exists():
            assert target.read_text().startswith("---\nname: codexspec:cleanup\n")
            assert "<!-- CODEXSPEC START -->" not in target.read_text()


@pytest.mark.parametrize("integration", ["claude", "codex"])
@pytest.mark.parametrize("redirect", ["symbolic link", "reparse point"])
def test_s15b_installation_explains_redirect_before_writing(tmp_path, monkeypatch, integration, redirect):
    from types import SimpleNamespace

    from codexspec.commands import install_commands_to_subdir
    from codexspec.integrations.codex import CodexIntegration
    from tests.cleanup_support import link

    actual = tmp_path.resolve() / "destination"
    actual.mkdir()
    templates = ROOT / "templates/commands"
    if redirect == "symbolic link":
        parent = actual.parent / "redirect"
        link(actual, parent)
    else:
        parent = actual
        lstat = Path.lstat

        def observe(path):
            info = lstat(path)
            if path == parent:
                return SimpleNamespace(st_mode=info.st_mode, st_file_attributes=0x400)
            return info

        monkeypatch.setattr(Path, "lstat", observe)
    project = parent / "project"
    with pytest.raises(ValueError, match=redirect):
        if integration == "claude":
            install_commands_to_subdir(project / ".claude/commands/codexspec", templates, force=True)
        else:
            CodexIntegration().install_skills(project, templates, force=True)
    assert not list(actual.iterdir())


@pytest.mark.parametrize("entry", ["config", "direct"])
@pytest.mark.parametrize("change", ["edits", "remove", "permissions", "inventory", "sibling", "replacement", "stable"])
def test_s15b_translation_publication_preserves_late_edits(project, monkeypatch, initial_install, entry, change):
    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.commands.installer import update_installed_command_frontmatter
    from codexspec.installations.metadata import METADATA
    from codexspec.worktrees import write_worktrees

    monkeypatch.chdir(project)
    cli = CliRunner()
    initial_install(project, cli, ["init", ".", "--no-git", "--ai", "claude", "--lang", "en"])
    write_worktrees(project / ".codexspec/config.yml", False)
    folder = (project / PLUGIN).parent
    target = folder / ("review-code.md" if change == "sibling" else "cleanup.md")
    control = folder / "constitution.md"
    before = {path: path.read_bytes() for path in folder.glob("*.md")}
    marker = b"\n<!-- private translation test -->\n"
    before[target] += marker
    target.write_bytes(before[target])
    saved = b"---\ndescription: draft\n---\r\nnew project content\n"
    original = os.chmod
    replaced = []

    def on_stage(path, mode, *args, **kwargs):
        original(path, mode, *args, **kwargs)
        if not isinstance(path, (Path, str)) or Path(path).parent != folder:
            return
        if not Path(path).name.startswith(".codexspec-install-") or marker not in Path(path).read_bytes():
            return
        replaced.append(True)
        if change in {"edits", "sibling"}:
            target.write_bytes(saved)
        elif change == "remove":
            target.unlink()
        elif change == "permissions":
            original(target, 0o600 if os.name != "nt" else 0o444)
        elif change == "inventory":
            inventory = project / METADATA
            info = json.loads(inventory.read_bytes())
            del info["files"][target.relative_to(project).as_posix()]
            inventory.write_text(json.dumps(info))
        elif change == "replacement":
            alternate = project / "new"
            alternate.write_bytes(before[target])
            os.replace(alternate, target)

    monkeypatch.setattr(os, "chmod", on_stage)
    if entry == "config":
        result = cli.invoke(app, ["config", "--set-interaction-lang", "zh-CN"])
        assert result.exit_code == 0, result.output
    else:
        count = update_installed_command_frontmatter(folder, ROOT / "templates/commands", "zh-CN")
        changed = sum(path.read_bytes() != data for path, data in before.items() if path != target)
        assert count == changed + (change == "stable")
    assert replaced == [True] and control.read_bytes() != before[control]
    assert not list(folder.glob(".codexspec-install-*"))
    if change == "remove":
        assert not target.exists()
    elif change == "stable":
        assert target.read_bytes() != before[target] and target.read_bytes().endswith(marker)
    elif change in {"edits", "sibling"}:
        assert target.read_bytes() == saved
    else:
        assert target.read_bytes() == before[target]
        if change == "permissions":
            assert target.stat().st_mode & 0o222 == (0o200 if os.name != "nt" else 0)


@pytest.mark.parametrize(
    ("host", "target"),
    [
        ("codex", SCRIPTS),
        ("codex", CLEANUP_SKILL),
        ("claude", PLUGIN),
        ("claude", PLUGIN.with_name("cleanup.md")),
        ("both", SCRIPTS),
    ],
)
@pytest.mark.parametrize("force", [False, True])
def test_s15b_dangling_config_cannot_become_an_installed_output(project, monkeypatch, host, target, force):
    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.installations.metadata import METADATA
    from tests.cleanup_support import link

    monkeypatch.chdir(project)
    config = project / ".codexspec/config.yml"
    config.parent.mkdir()
    link(project / target, config)
    cli = CliRunner()
    args = ["init", ".", "--ai", host, "--no-git", "--lang", "en"]
    outcome = cli.invoke(app, args + (["--force"] if force else []))
    assert outcome.exit_code == 1 and config.is_symlink() and not config.exists()
    assert not (project / METADATA).exists()
    assert not (project / SCRIPTS).exists() and not (project / target).exists()
    config.unlink()
    result = cli.invoke(app, args)
    assert result.exit_code == 0, result.output
    assert (project / SCRIPTS).read_bytes() == HELPER.read_bytes()
    assert (project / target).is_file() and (project / METADATA).is_file()


@pytest.mark.parametrize("style", ["symlink", "hardlink", "normal"])
@pytest.mark.parametrize("output", ["config", "script", "template", "context"])
def test_s15b_later_init_writers_cannot_reach_the_shared_helper(project, monkeypatch, style, output):
    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.installations.metadata import METADATA
    from codexspec.installations.upgrade import CleanupInstall
    from tests.cleanup_support import link

    monkeypatch.chdir(project)
    helper = project / SCRIPTS
    other = (
        project
        / {
            "config": ".codexspec/config.yml",
            "script": ".codexspec/scripts/common." + ("ps1" if os.name == "nt" else "sh"),
            "template": ".codexspec/templates/docs/design-template.md",
            "context": "CLAUDE.md",
        }[output]
    )
    install = CleanupInstall.install_helper
    published = []

    def after(self, path):
        install(self, path)
        if path == helper:
            assert path.read_bytes() == HELPER.read_bytes()
            published.append(path.stat().st_mode)
            if style == "symlink":
                link(path, other)
            if style == "hardlink":
                os.link(path, other)

    monkeypatch.setattr(CleanupInstall, "install_helper", after)
    result = CliRunner().invoke(app, ["init", ".", "--ai", "both", "--no-git", "--lang", "en", "--force"])
    assert published == [helper.stat().st_mode]
    assert helper.read_bytes() == HELPER.read_bytes()
    if style == "normal":
        assert result.exit_code == 0 and other.is_file() and (project / METADATA).is_file()
    else:
        assert result.exit_code == 1 and not (project / METADATA).exists()
        assert other.samefile(helper)


@pytest.mark.parametrize("name", [SCRIPTS, PLUGIN, PLUGIN.with_name("cleanup.md"), CLEANUP_SKILL])
@pytest.mark.parametrize("change", ["leaf", "staged", "parent", "nested", "independent"])
def test_s15b_tracked_deletion_by_physical_spelling(repo, name, change):
    from codexspec.installations.upgrade import check_cleanup_destinations

    target = repo / name
    alternative = target.with_name(target.name.swapcase())
    if change == "parent":
        alternative = target.parent.with_name(target.parent.name.swapcase()) / target.name
    if change == "independent":
        alternative = target.with_name("independent.txt")
    alternative.parent.mkdir(parents=True)
    alternative.write_bytes(b"intentional deletion\n")
    same = target.is_file() and target.samefile(alternative)
    tracked = alternative.relative_to(repo).as_posix()
    git(repo, "add", "-f", "--", tracked)
    git(repo, "commit", "-m", "test: recorded spelling")
    assert tracked in git(repo, "ls-tree", "-r", "--name-only", "HEAD").stdout.splitlines()
    if change == "staged":
        git(repo, "rm", "-q", "--", tracked)
    else:
        alternative.unlink()
    if change == "nested":
        git(repo / name.parts[0], "init")
    index = repo / ".git/index"
    prior = index.read_bytes()
    if same:
        with pytest.raises(ValueError, match="deleted"):
            check_cleanup_destinations(repo, [name.as_posix()], overwrite=False)
    else:
        check_cleanup_destinations(repo, [name.as_posix()], overwrite=False)
    check_cleanup_destinations(repo, [name.as_posix()], overwrite=True)
    assert not target.exists() and index.read_bytes() == prior


@pytest.mark.parametrize("entry", ["init", "claude", "codex", "custom"])
@pytest.mark.parametrize("staged", [False, True])
def test_s15b_real_installer_honors_alias_deletions(repo, monkeypatch, initial_install, entry, staged):
    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.commands import install_commands_to_subdir
    from codexspec.installations.metadata import METADATA
    from codexspec.integrations.codex import CodexIntegration

    monkeypatch.chdir(repo)
    cli = CliRunner()
    args = ["init", ".", "--ai", "both", "--no-git", "--lang", "en"]
    if entry == "init":
        initial_install(repo, cli, args)
    name = {
        "init": SCRIPTS,
        "claude": PLUGIN.with_name("cleanup.md"),
        "codex": CLEANUP_SKILL,
        "custom": Path("bundle/cleanup-helper.py"),
    }[entry]
    target = repo / name
    target.parent.mkdir(parents=True, exist_ok=True)
    alternate = target.with_name(target.name.swapcase())
    if entry == "init":
        temp = target.with_name("new-spelling")
        target.rename(temp)
        temp.rename(alternate)
        git(repo, "add", "-f", "--", METADATA)
    else:
        alternate.write_bytes(b"project-owned\n")
    same = target.is_file() and target.samefile(alternate)
    recorded = alternate.relative_to(repo).as_posix()
    git(repo, "add", "-f", "--", recorded)
    git(repo, "commit", "-m", "test: spelling of installed file")
    assert recorded in git(repo, "ls-tree", "-r", "--name-only", "HEAD").stdout.splitlines()
    if staged:
        git(repo, "rm", "-q", "--", recorded)
    else:
        alternate.unlink()
    index = repo / ".git/index"
    before = index.read_bytes()

    def direct():
        if entry == "codex":
            return CodexIntegration().install_skills(repo, ROOT / "templates/commands")
        return install_commands_to_subdir(target.parent, ROOT / "templates/commands")

    if entry == "init":
        result = cli.invoke(app, args, input="y\n")
        if same:
            assert result.exit_code == 1 and "deleted" in result.output
        else:
            assert result.exit_code == 0, result.output
    elif same:
        with pytest.raises(ValueError, match="deleted"):
            direct()
    else:
        assert direct() > 0
    assert target.exists() != same and index.read_bytes() == before


@pytest.mark.parametrize("when", ["new-config", "update-config", "prompt"])
def test_s15b_init_honors_a_save_after_choosing_the_destination(repo, monkeypatch, when):
    from typer.testing import CliRunner

    import codexspec
    from codexspec.installations.metadata import METADATA
    from codexspec.installations.upgrade import CleanupInstall
    from tests.cleanup_support import link

    monkeypatch.chdir(repo)
    helper = repo / SCRIPTS
    config = repo / ".codexspec/config.yml"
    context = repo / "CLAUDE.md"
    if when == "update-config":
        config.parent.mkdir()
        config.write_text("project: {ai: codex}\nlanguage: {interaction: es}\n")
    if when == "prompt":
        context.write_text("Existing instructions\n")
    local = b"project: {ai: claude}\nlanguage: {interaction: de}\n"
    install = CleanupInstall.install_helper
    changed = []

    def after(self, path):
        install(self, path)
        if path != helper or when == "prompt":
            return
        changed.append(path)
        if when == "new-config":
            config.write_bytes(local)
        else:
            config.unlink()
            link(helper, config)

    def confirm(_lang):
        changed.append(helper)
        context.unlink()
        link(helper, context)
        return True

    monkeypatch.setattr(CleanupInstall, "install_helper", after)
    monkeypatch.setattr(codexspec, "confirm_add_compliance", confirm)
    result = CliRunner().invoke(codexspec.app, ["init", ".", "--ai", "claude", "--no-git", "--lang", "en"])
    assert changed == [helper]
    assert helper.read_bytes() == HELPER.read_bytes()
    assert result.exit_code == 1 and not (repo / METADATA).exists()
    if when == "new-config":
        assert config.read_bytes() == local
    else:
        assert (context if when == "prompt" else config).samefile(helper)


def _scan_release(project, monkeypatch, initial, proposed, *, release_version="1.1.0"):
    from contextlib import contextmanager

    from codexspec.installations import cli
    from codexspec.installations.metadata import METADATA, metadata_bytes

    for name, data in initial.items():
        path = project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    (project / ".codexspec/config.yml").write_text("project: {ai: codex}\nlanguage: {interaction: en}\n")
    old = metadata_bytes("1.0.0", "codex", "en", initial)
    (project / METADATA).write_bytes(old)
    git(project, "add", "-f", "--", ".codexspec")
    git(project, "commit", "-m", "test: installed scripts")

    class Release:
        version = release_version

        def render(self, *_args):
            return proposed

    @contextmanager
    def acquire():
        yield Release()

    monkeypatch.setattr(cli, "acquire_release", acquire)
    return old


@pytest.mark.parametrize("action", ["update", "add", "retire"])
@pytest.mark.parametrize("origin", ["here", "up", "tree", "absolute-up", "redirect", "edited"])
def test_s15b_scan_upgrade_from_an_ordinary_child(project, monkeypatch, origin, action):
    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.installations.metadata import METADATA, metadata_bytes
    from tests.cleanup_support import link

    helper = project / SCRIPTS
    name = SCRIPTS.as_posix()
    scripts = {".codexspec/scripts/common.sh": b"unchanged\n"}
    initial = scripts if action == "add" else {**scripts, name: b"old helper\n"}
    proposed = scripts if action == "retire" else {**scripts, name: b"new helper\n"}
    old = _scan_release(project, monkeypatch, initial, proposed)
    child = project / "inside"
    child.mkdir()
    monkeypatch.chdir(project if origin == "here" else child)
    if origin == "redirect":
        link(child, project / "pointer")
    if origin == "edited":
        helper.write_bytes(b"changed locally\n")
    start = {"here": ".", "tree": "../..", "absolute-up": str(child / ".."), "redirect": "../pointer/.."}.get(
        origin, ".."
    )
    result = CliRunner().invoke(app, ["scan", start, "--upgrade", "--yes"])
    if origin in {"redirect", "edited"}:
        assert result.exit_code != 0 and (project / METADATA).read_bytes() == old
        if origin == "edited":
            assert helper.read_bytes() == b"changed locally\n"
        else:
            assert (helper.read_bytes() if helper.exists() else None) == initial.get(name)
    else:
        assert result.exit_code == 0, result.output
        assert (helper.read_bytes() if helper.exists() else None) == proposed.get(name)
        assert (project / METADATA).read_bytes() == metadata_bytes("1.1.0", "codex", "en", proposed)


@pytest.mark.parametrize("action", ["retire", "update", "add"])
@pytest.mark.parametrize("change", ["authority", "destination", "stable"])
def test_s15b_pending_ordinary_script_respects_new_index_changes(project, monkeypatch, change, action):
    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.installations import upgrade
    from codexspec.installations.metadata import METADATA, metadata_bytes

    monkeypatch.chdir(project)
    first = ".codexspec/scripts/common.sh"
    later = ".codexspec/scripts/review-context.sh"
    initial = {first: b"previous script\n", SCRIPTS.as_posix(): b"helper\n"}
    if action != "add":
        initial[later] = b"old tool\n"
    new = {**initial, first: b"updated common\n"}
    if action == "retire":
        del new[later]
    else:
        new[later] = b"updated tool\n"
    old = _scan_release(project, monkeypatch, initial, new)
    publish = upgrade.atomic_write
    writes = []
    name = METADATA if change == "authority" else later
    staged = metadata_bytes("1.0.0", "codex", "en", {first: initial[first]}) if change == "authority" else b"local\n"

    def after(path, *args, **kwargs):
        publish(path, *args, **kwargs)
        writes.append(path)
        if path != project / first or change == "stable":
            return
        target = project / name
        before = target.read_bytes() if target.exists() else None
        target.write_bytes(staged)
        git(project, "add", "-f", "--", name)
        if before is None:
            target.unlink()
        else:
            target.write_bytes(before)

    monkeypatch.setattr(upgrade, "atomic_write", after)
    result = CliRunner().invoke(app, ["scan", ".", "--upgrade", "--yes"])
    assert writes[0] == project / first and (project / first).read_bytes() == new[first]
    output = project / later
    if change == "stable":
        assert result.exit_code == 0, result.output
        assert (output.read_bytes() if output.exists() else None) == new.get(later)
        assert (project / METADATA).read_bytes() != old
    else:
        assert result.exit_code == 1 and "partial" in result.output.lower(), result.output
        assert (output.read_bytes() if output.exists() else None) == initial.get(later)
        assert writes == [project / first] and (project / METADATA).read_bytes() == old
        assert git(project, "show", ":" + name).stdout.encode() == staged


@pytest.fixture(scope="module")
def _initial_renders():
    return {}


@pytest.fixture
def fresh_project(project, monkeypatch, _initial_renders):
    """Reuse only the first, pristine release preview in the writer tests."""
    from codexspec.installations import render

    original = render.render_installation
    first = True

    def preview(root, ai, language):
        nonlocal first
        if not first:
            # The final inventory must see the files actually written by init.
            return original(root, ai, language)
        first = False
        # CLAUDE.md embeds the project name. Existing context files or an
        # ignore file would also affect the preview, so refuse any other layout.
        assert root == project
        assert {p.name for p in root.iterdir()} == {".git", "README.md"}
        key = root.name, ai, language
        if key not in _initial_renders:
            _initial_renders[key] = original(root, ai, language)
        return _initial_renders[key].copy()

    monkeypatch.setattr(render, "render_installation", preview)
    return project


def test_s15b_preview_is_private_and_publication_rereads_the_project(fresh_project, _initial_renders):
    from codexspec.installations.render import render_installation

    preview = render_installation(fresh_project, "both", "en")
    initial = _initial_renders[fresh_project.name, "both", "en"]
    assert preview == initial
    del preview["AGENTS.md"]
    assert "AGENTS.md" in initial
    (fresh_project / "AGENTS.md").write_bytes(b"local context after preview\n")
    final = render_installation(fresh_project, "both", "en")
    assert b"local context after preview" in final["AGENTS.md"]
    assert b"local context after preview" not in initial["AGENTS.md"]


def _assert_redirect_refused(message, destination, kind):
    # Rich can wrap the diagnostic and the path across lines.
    if kind in {"mount", "portable"}:
        expected = "unsafe mounted installation path"
    elif kind == "hardlink":
        expected = f"shared hard link: {destination}"
    else:
        assert kind in {"symlink", "skip"}
        reason = "reparse point" if os.name == "nt" else "symbolic link"
        expected = f"{reason}: {destination}"
    assert "".join(expected.split()) in "".join(message.split()), message


def _redirect_later_output(monkeypatch, destination, published, kind):
    from codexspec import cleanup_runtime as runtime
    from tests.cleanup_support import link

    destination.parent.mkdir(parents=True, exist_ok=True)
    if kind in ("symlink", "hardlink"):
        destination.unlink(missing_ok=True)
        if kind == "hardlink":
            os.link(published, destination)
        else:
            link(published, destination)
    if kind in ("mount", "portable", "unrelated"):
        if kind != "unrelated":
            destination.write_bytes(b"project-owned\n")
        if kind == "portable":
            mounted = os.path.ismount
            monkeypatch.setattr(runtime, "mounts", set)
            monkeypatch.setattr(os.path, "ismount", lambda p: Path(p) == destination or mounted(p))
        else:
            mounts = runtime.mounts() | {destination if kind == "mount" else published.parent / "unrelated"}
            monkeypatch.setattr(runtime, "mounts", lambda: mounts)


@pytest.mark.parametrize("entry", ["direct", "codex", "both"])
@pytest.mark.parametrize("after", ["render", "section", "profile", "commit"])
@pytest.mark.parametrize("kind", ["symlink", "hardlink", "mount", "portable", "unrelated"])
def test_s15b_revalidate_every_context_writer(fresh_project, monkeypatch, entry, after, kind):
    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.installations.metadata import METADATA
    from codexspec.integrations import codex

    project = fresh_project
    monkeypatch.chdir(project)
    destination = project / "AGENTS.md"
    published = project / (CLEANUP_SKILL if entry == "direct" else SCRIPTS)
    api = codex.CodexIntegration
    owner = {"section": Path, "render": api}.get(after, codex)
    name = {
        "render": "_context_section",
        "section": "write_text",
        "profile": "inject_profile_block",
        "commit": "inject_commit_guidance",
    }[after]
    emit = getattr(owner, name)
    seen = []

    def inject(path, *args, **kw):
        output = emit(path, *args, **kw)
        if not seen and (path == destination or (after == "render" and published.exists())):
            seen.append((published.read_bytes(), published.stat().st_mode))
            _redirect_later_output(monkeypatch, destination, published, kind)
        return output

    monkeypatch.setattr(owner, name, inject)
    if entry == "direct":
        try:
            api().install(project, ROOT / "templates/commands", force=True)
            code, message = 0, ""
        except (OSError, ValueError, RuntimeError) as exc:
            code, message = 1, str(exc)
    else:
        result = CliRunner().invoke(app, ["init", ".", "--ai", entry, "--force", "--no-git", "--lang", "en"])
        code, message = result.exit_code, result.output
    assert seen == [(published.read_bytes(), published.stat().st_mode)]
    assert (project / METADATA).is_file() == (entry != "direct" and kind == "unrelated")
    if kind == "unrelated":
        assert code == 0 and "CODEXSPEC SPECS START" in destination.read_text(encoding="utf-8")
    else:
        assert code == 1
        _assert_redirect_refused(message, destination, kind)
        if kind in ("mount", "portable"):
            assert destination.read_bytes() == b"project-owned\n"
        else:
            assert destination.samefile(published)


@pytest.mark.parametrize(
    "host,published",
    [("codex", CLEANUP_SKILL), ("claude", PLUGIN.with_name("cleanup.md")), ("both", SCRIPTS), ("both", PLUGIN)],
)
@pytest.mark.parametrize(
    "kind", ["symlink", "hardlink", "mount", "portable", "unrelated", "skip", "existing", "edited"]
)
def test_s15b_revalidate_later_review_standard(fresh_project, monkeypatch, host, published, kind):
    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.installations.metadata import METADATA

    project = fresh_project
    monkeypatch.chdir(project)
    area = project / ".codexspec/review-code"
    destination = area / "index.md"
    protected = project / published
    original = Path.write_bytes
    seen = []

    def write(path, data):
        result = original(path, data)
        if not seen and path.is_relative_to(area):
            assert not destination.exists() and path != destination
            seen.append((protected.read_bytes(), protected.stat().st_mode))
            if kind in ("existing", "edited"):
                content = (ROOT / "templates/review-code/index.md").read_bytes() if kind == "existing" else b"edited\n"
                original(destination, content)
            else:
                _redirect_later_output(monkeypatch, destination, protected, "symlink" if kind == "skip" else kind)
        return result

    monkeypatch.setattr(Path, "write_bytes", write)
    args = ["init", ".", "--ai", host, "--no-git", "--lang", "en"]
    result = CliRunner().invoke(app, args + ([] if kind in ("skip", "existing", "edited") else ["--force"]))
    assert seen == [(protected.read_bytes(), protected.stat().st_mode)]
    if kind in ("unrelated", "existing"):
        assert result.exit_code == 0 and (project / METADATA).is_file()
        assert destination.read_bytes() == (ROOT / "templates/review-code/index.md").read_bytes()
    elif kind == "edited":
        assert result.exit_code == 1 and not (project / METADATA).is_file()
        reason = "installed content does not match expected release: .codexspec/review-code/index.md"
        assert "".join(reason.split()) in "".join(result.output.split()), result.output
        assert destination.read_bytes() == b"edited\n"
    else:
        assert result.exit_code == 1 and not (project / METADATA).exists()
        _assert_redirect_refused(result.output, destination, kind)
        if kind in ("mount", "portable"):
            assert destination.read_bytes() == b"project-owned\n"
        else:
            assert destination.samefile(protected)


def _additional_owner(project, owner):
    git(owner, "init", "-b", "main")
    git(owner, "config", "user.name", "Fixture")
    git(owner, "config", "user.email", "fixture@codexspec.invalid")
    target = project / ".codexspec"
    if target.is_dir():
        git(owner, "add", "-f", "--", target.relative_to(owner).as_posix())
        git(owner, "commit", "-m", "test: second owner")


@pytest.mark.parametrize("side", ["outer", "inner"])
@pytest.mark.parametrize(
    "when,subject,action",
    [
        ("before", "authority", "helper"),
        ("before", "authority", "current"),
        ("before", "script", "retire"),
        ("before", "script", "add"),
        ("confirm", "script", "script"),
        ("after", "authority", "helper"),
        ("after", "authority", "drop-helper"),
        ("after", "authority", "script"),
        ("after", "authority", "retire"),
        ("after", "authority", "add"),
        ("after", "authority", "publish"),
        ("after", "script", "script"),
        ("after", "script", "add"),
        ("after", "script", "retire"),
        ("after", "helper", "helper"),
        ("after", "helper", "drop-helper"),
        ("after", "other", "helper"),
        ("stable", "none", "current"),
        ("stable", "none", "retire"),
        ("stable", "none", "add"),
        ("stable", "none", "helper"),
    ],
)
def test_s15b_scan_protects_the_actual_indices_of_all_pending_files(repo, monkeypatch, side, when, subject, action):
    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.installations import cli, upgrade
    from codexspec.installations.metadata import METADATA, metadata_bytes

    outer = repo
    project = outer / "inside" if side == "outer" else outer
    project.mkdir(exist_ok=True)
    monkeypatch.chdir(project)
    first = ".codexspec/scripts/common.sh"
    later = ".codexspec/scripts/review-context.sh"
    helper = SCRIPTS.as_posix()
    initial = {first: b"old common\n", helper: b"recorded helper\n"}
    if action != "add":
        initial[later] = b"old script\n"
    proposed = initial.copy()
    if action != "current":
        proposed[first] = b"first update\n"
    if action in ("retire", "drop-helper"):
        del proposed[later if action == "retire" else helper]
    elif action in ("helper", "script", "add"):
        proposed[helper if action == "helper" else later] = b"updated tool\n"
    version = "1.0.0" if action == "current" else "1.1.0"
    old = _scan_release(project, monkeypatch, initial, proposed, release_version=version)
    fresh = project if side == "outer" else project / ".codexspec"
    _additional_owner(project, fresh)
    owner = outer if side == "outer" else fresh
    name = {"authority": METADATA, "script": later, "helper": helper}.get(subject, "")
    path = project / name if name else owner / "independent"
    relative = path.relative_to(owner).as_posix()
    staged = (
        metadata_bytes("1.0.0", "codex", "en", {first: initial[first]}) if subject == "authority" else b"only staged\n"
    )

    def change_index():
        saved = path.read_bytes() if path.exists() else None
        path.write_bytes(staged)
        git(owner, "add", "-f", "--", relative)
        if saved is None:
            path.unlink()
        else:
            path.write_bytes(saved)

    if when == "before":
        change_index()
    publish = upgrade.atomic_write
    calls = []

    def intervene(destination, *args, **kw):
        publish(destination, *args, **kw)
        calls.append(destination)
        if when == "after" and destination == project / first:
            change_index()

    monkeypatch.setattr(upgrade, "atomic_write", intervene)
    command = ["scan", ".", "--upgrade"]
    if when == "confirm":
        # Change only the later file's index after the plan is shown. No file should be written.
        def confirm(*_args, **_kwargs):
            assert not calls
            change_index()
            return "y"

        monkeypatch.setattr(cli, "is_interactive", lambda: True)
        monkeypatch.setattr(cli.Prompt, "ask", confirm)
    else:
        command.append("--yes")
    outcome = CliRunner().invoke(app, command)
    safe = subject in ("other", "none")
    if when != "stable":
        assert git(owner, "show", ":" + relative).stdout.encode() == staged
    if safe:
        assert outcome.exit_code == 0, outcome.output
        expected = proposed
        assert (project / METADATA).read_bytes() == metadata_bytes(version, "codex", "en", proposed)
    else:
        assert outcome.exit_code == 1, outcome.output
        assert ("partial" in outcome.output.lower()) == (when == "after")
        assert calls == ([project / first] if when == "after" else [])
        assert (project / METADATA).read_bytes() == old
        if subject == "script" and action == "add":
            reason = f"locally deleted affected file: {relative}"
        else:
            reason = f"staged local modification: {name}"
        # Rich can wrap the affected path across lines.
        assert "".join(reason.split()) in "".join(outcome.output.split()), outcome.output
        expected = {**initial, first: proposed[first]} if when == "after" else initial
    for key in (first, later, helper):
        target = project / key
        assert (target.read_bytes() if target.exists() else None) == expected.get(key)


@pytest.mark.parametrize("gitlink", [False, True])
def test_s15b_scan_ignores_unowned_enclosing_paths(repo, monkeypatch, gitlink):
    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.installations.metadata import METADATA, metadata_bytes

    outer = repo
    project = outer / "inside"
    project.mkdir()
    monkeypatch.chdir(project)
    _additional_owner(project, project)
    start = {SCRIPTS.as_posix(): b"installed\n", ".codexspec/scripts/common.sh": b"old\n"}
    proposed = {SCRIPTS.as_posix(): b"updated\n", ".codexspec/scripts/common.sh": b"new\n"}
    _scan_release(project, monkeypatch, start, proposed)
    if gitlink:
        git(outer, "add", "--", "inside")
        git(outer, "commit", "-m", "test: reference project")
    outcome = CliRunner().invoke(app, ["scan", ".", "--upgrade", "--yes"])
    assert outcome.exit_code == 0, outcome.output
    assert (project / METADATA).read_bytes() == metadata_bytes("1.1.0", "codex", "en", proposed)
    assert all((project / key).read_bytes() == data for key, data in proposed.items())


@pytest.mark.parametrize("entry", ["direct", "cli"])
@pytest.mark.parametrize("key", ["description", "argument-hint"])
@pytest.mark.parametrize(
    "form", ["key-only", "two-keys", "trailing", "note", "explicit", "explicit-empty", "plain-empty"]
)
@pytest.mark.parametrize("newline", ["\n", "\r\n"])
def test_s15b_language_respects_a_key_without_a_value_indicator(
    project, monkeypatch, initial_install, entry, key, form, newline
):
    import yaml
    from typer.testing import CliRunner

    from codexspec import app
    from codexspec.commands.installer import update_installed_command_frontmatter
    from codexspec.worktrees import write_worktrees

    monkeypatch.chdir(project)
    cli = CliRunner()
    initial_install(project, cli, ["init", ".", "--no-git", "--ai", "claude", "--lang", "en"])
    write_worktrees(project / ".codexspec/config.yml", False)
    target = project / PLUGIN.with_name("cleanup.md")
    other = "argument-hint" if key == "description" else "description"
    command = target.with_name("review-code.md")
    previous = command.read_bytes()
    tools = "allowed-tools: Read  # keep this restriction"
    first = {
        "key-only": f"? {key}",
        "two-keys": f"? {key}\n? {other}",
        "trailing": f"? {key}",
        "note": f"? '{key}'  # note:\n# more: notes",
        "explicit": f"? {key}\n: original  # local",
        "explicit-empty": f"? {key}\n:  # local",
        "plain-empty": f"{key}:  # local",
    }[form]
    header = tools + "\n" + first if form == "trailing" else first + "\n" + tools
    if form not in ("two-keys", "trailing"):
        header += "\n" + other + ": original"
    old = yaml.safe_load(header)
    body = "---\nproject text\n---\nallowed-tools: local\n".replace("\n", newline).encode()
    original = ("---\n" + header + "\n").replace("\n", newline).encode() + body
    target.write_bytes(original)
    if entry == "direct":
        assert update_installed_command_frontmatter(target.parent, ROOT / "templates/commands", "zh-CN") > 0
    else:
        result = cli.invoke(app, ["config", "--set-interaction-lang", "zh-CN"])
        assert result.exit_code == 0, result.output
    assert command.read_bytes() != previous
    data = target.read_bytes()
    assert data.endswith(body) and (tools + newline).encode() in data
    current = yaml.safe_load(data.split(b"---", 2)[1])
    assert set(current) == set(old) and current["allowed-tools"] == "Read"
    if form in ("two-keys", "trailing"):
        assert data == original
    else:
        translated = json.loads((ROOT / "templates/translations/zh-CN.json").read_text(encoding="utf-8"))["cleanup"]
        assert current[other] and current[other] == translated[other] != "original"
        if form in ("key-only", "note"):
            assert (first.replace("\n", newline) + newline).encode() in data
            assert current[key] is None
        else:
            assert current[key] and current[key] == translated[key] != "original"
            assert ("  # local" + newline).encode() in data


@pytest.mark.parametrize(
    "case",
    [
        "absent",
        "translated",
        "empty",
        "no-description",
        "bad-text",
        "directory",
        "symlink",
        "ancestor",
        "hardlink",
        "markup",
        "brackets",
        "escape",
        "crlf",
        "other-command",
        "unreadable",
        "mounted",
        "mounted-parent",
        "non-directory",
    ],
)
def test_s15a_s15b_command_list_keeps_usable_translations_in_existing_projects(tmp_path, monkeypatch, case):
    from typer.testing import CliRunner

    from codexspec import app, cleanup_runtime
    from codexspec.commands.installer import get_commands_metadata, get_installed_commands_metadata
    from tests.cleanup_support import link

    project = tmp_path.resolve() / "unupgraded project"
    folder = project / ".claude/commands/codexspec"
    folder.mkdir(parents=True)
    target = folder / ("debug.md" if case == "other-command" else "cleanup.md")
    other = project.parent / "outside"
    text = {
        "markup": "Example [/bold] in prose",
        "brackets": "[red]示例[/red] :rocket:",
        "escape": "Action \x1b[34mdata",
    }.get(case, "项目已有的描述")
    raw = f"---\ndescription: {text}\n---\nBody\n".encode()
    other.write_bytes(raw)
    if case == "directory" or case == "other-command":
        target.mkdir()
    elif case == "empty":
        target.touch()
    elif case == "bad-text":
        target.write_bytes(b"\xff\xff")
    elif case == "no-description":
        target.write_text("---\nname: cleanup\n---\nBody\n")
    elif case == "symlink":
        link(other, target)
    elif case == "hardlink":
        os.link(other, target)
    elif case == "ancestor":
        folder.rmdir()
        elsewhere = project.parent / "other"
        elsewhere.mkdir()
        (elsewhere / target.name).write_bytes(raw)
        link(elsewhere, folder)
    elif case == "non-directory":
        folder.rmdir()
        folder.write_bytes(b"file")
    elif case != "absent":
        target.write_bytes(raw.replace(b"\n", b"\r\n") if case == "crlf" else raw)
    if case == "unreadable":
        file_open = Path.open
        low_open = os.open

        def deny(path, *args, **kwargs):
            if path == target:
                raise PermissionError("unavailable translation")
            return file_open(path, *args, **kwargs)

        def deny_low(path, *args, **kwargs):
            if not isinstance(path, int) and Path(path) == target:
                raise PermissionError("unavailable translation")
            return low_open(path, *args, **kwargs)

        monkeypatch.setattr(Path, "open", deny)
        monkeypatch.setattr(os, "open", deny_low)
    if case in {"mounted", "mounted-parent"}:
        monkeypatch.setattr(cleanup_runtime, "mounts", lambda: {folder if case == "mounted-parent" else target})
    neighbor = folder / "constitution.md"
    independent = case not in {"non-directory", "ancestor", "mounted-parent"}
    if independent:
        neighbor.write_text("---\ndescription: A regular neighbor\n---\n")
    monkeypatch.chdir(project)
    monkeypatch.setenv("COLUMNS", "220")
    defaults = get_commands_metadata()
    expected = next(c["description"] for c in defaults if c["file_name"] == target.name)
    if case in {"translated", "crlf", "markup", "brackets", "escape"}:
        expected = text
    items = get_installed_commands_metadata()
    assert [c["name"] for c in items] == [c["name"] for c in defaults]
    assert next(c["description"] for c in items if c["file_name"] == target.name) == expected
    result = CliRunner().invoke(app, ["list-commands"])
    assert result.exit_code == 0, result.exception
    assert all(c["display_name"] in result.stdout for c in defaults)
    assert expected.replace("\x1b", r"\x1b") in result.stdout
    if independent:
        assert "A regular neighbor" in result.stdout
    assert other.read_bytes() == raw and not (project / ".codexspec").exists()


def test_s15a_s15b_command_list_never_waits_on_a_pipe(tmp_path):
    import subprocess
    import sys

    from codexspec.commands.installer import get_commands_metadata

    if not hasattr(os, "mkfifo"):
        return
    target = tmp_path / ".claude/commands/codexspec/cleanup.md"
    target.parent.mkdir(parents=True)
    os.mkfifo(target)
    proc = subprocess.run(
        [
            sys.executable,
            "-B",
            "-c",
            "import sys; sys.path.insert(0,sys.argv.pop(1)); import codexspec; codexspec.app()",
            str(ROOT / "src"),
            "list-commands",
        ],
        cwd=tmp_path,
        env={**os.environ, "COLUMNS": "240", "PYTHONIOENCODING": "utf-8"},
        capture_output=True,
        encoding="utf-8",
        timeout=12,
        check=True,
    )
    assert all(c["display_name"] in proc.stdout for c in get_commands_metadata())
    assert target.is_fifo()


@pytest.mark.parametrize("size", [2, 6])
@pytest.mark.parametrize(
    "kind", ["none", "mixed", "tracked", "staged-new", "staged-delete", "modified", "alias", "unrelated"]
)
def test_s15b_checked_membership_in_enclosing_checkout(repo, monkeypatch, size, kind):
    from collections import Counter

    from codexspec.installations import upgrade
    from codexspec.installations.metadata import METADATA, SHARED_CLEANUP_HELPER

    parent = repo
    child = parent / "literal[abc]"
    names = [
        METADATA,
        SHARED_CLEANUP_HELPER,
        ".codexspec/scripts/review-context.sh",
        ".codexspec/scripts/common.sh",
        ".codexspec/review-code/index.md",
        ".codexspec/scripts/extra",
    ][:size]
    paths = [child / name for name in names]
    for i, path in enumerate(paths):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(f"record-{i}".encode())
        if kind == "tracked" or kind != "none" and i % 2 == 0:
            git(parent, "add", "--", path.relative_to(parent).as_posix())
    git(parent, "commit", "--allow-empty", "-m", "outer")
    _additional_owner(child, child)
    saved = {name: upgrade.state(child, name) for name in names}
    original = upgrade.ReadOnlyGit.run
    batch = upgrade.ReadOnlyGit.try_local_blobs
    queries = Counter()
    runners = []
    blobs = []

    def count_batch(runner, where, ids, output):
        runners.append(runner)
        if where == parent:
            queries["cat-file"] += 1
            blobs.extend(ids)
        return batch(runner, where, ids, output)

    def count(runner, where, *args, **kwargs):
        runners.append(runner)
        if where == parent and args[0] == "cat-file":
            blobs.append(args[2])
        if where == parent:
            queries[args[0]] += 1
        return original(runner, where, *args, **kwargs)

    monkeypatch.setattr(upgrade.ReadOnlyGit, "run", count)
    monkeypatch.setattr(upgrade.ReadOnlyGit, "try_local_blobs", count_batch)
    indexes = [location / ".git/index" for location in (child, parent)]
    previous = None

    def check(blocked):
        nonlocal previous
        before = [p.read_bytes() for p in indexes]
        queries.clear()
        runners.clear()
        blobs.clear()
        if blocked:
            with pytest.raises(ValueError, match="staged|untracked"):
                upgrade._verify_destinations(child, saved)
        else:
            upgrade._verify_destinations(child, saved)
        assert before == [p.read_bytes() for p in indexes]
        assert runners and all(runner is runners[0] for runner in runners)
        assert runners[0] is not previous
        previous = runners[0]
        return tuple(queries[k] for k in ("ls-files", "diff", "ls-tree", "cat-file"))

    initial = check(False)
    expected = Counter(
        row.split()[2]
        for row in git(parent, "--literal-pathspecs", "ls-tree", "-r", "HEAD", "--", child.name).stdout.splitlines()
    )
    assert Counter(blobs) == expected
    assert check(False) == initial and Counter(blobs) == expected
    target = paths[1 if kind in {"staged-new", "alias", "none"} else 0].relative_to(parent).as_posix()
    if kind == "staged-delete":
        git(parent, "update-index", "--force-remove", "--", target)
    elif kind in {"staged-new", "modified", "none", "alias"}:
        if kind == "alias":
            target = target.upper()
        blob = git(parent, "hash-object", "-w", "README.md").stdout.strip()
        git(parent, "update-index", "--add", "--cacheinfo", "100644", blob, target)
    elif kind == "unrelated":
        extra = parent / "literala" / names[1]
        extra.parent.mkdir(parents=True)
        extra.write_bytes(b"unrelated")
        git(parent, "add", "--", extra.relative_to(parent).as_posix())
    if kind in {"staged-new", "modified", "staged-delete", "none", "alias"}:
        assert target in git(parent, "diff", "--cached", "--name-only").stdout.splitlines()
    blocked = kind in {"staged-new", "modified", "staged-delete", "none"} or (
        kind == "alias"
        and bool(upgrade._indexed_or_staged(parent, [paths[1].relative_to(parent).as_posix()], upgrade.ReadOnlyGit()))
    )
    later = check(blocked)
    assert later == check(blocked)
    owned = size if kind == "tracked" else 0 if kind == "none" else size // 2
    assert len(expected) == owned
    assert initial == (1 + bool(owned), 1, int(bool(owned)), int(bool(owned)))
    if kind != "alias":
        assert later[:2] == (2, 1)


@pytest.mark.parametrize(
    "destination", [PLUGIN, PLUGIN.with_name("cleanup.md"), CLEANUP_SKILL, "CodexSpec", "codex\u017fpec", "custom"]
)
def test_s15b_managed_direct_force(project, destination):
    from codexspec.commands.installer import install_commands_to_subdir
    from codexspec.installations.metadata import METADATA, metadata_bytes
    from codexspec.integrations.codex import CodexIntegration

    previous = {".codexspec/scripts/common.sh": b"previous"}
    file = project / next(iter(previous))
    file.parent.mkdir(parents=True)
    file.write_bytes(b"previous")
    manifest = project / METADATA
    manifest.write_bytes(metadata_bytes("0.7.32", "both", "en", previous))
    target = project / (PLUGIN if isinstance(destination, str) else destination)
    target.parent.mkdir(parents=True)
    target.write_bytes(b"project customization")
    templates = ROOT / "templates/commands"
    directory = target.parent
    if isinstance(destination, str):
        directory = directory.with_name(destination)
        directory.mkdir(exist_ok=True)
        if not directory.samefile(target.parent):
            assert install_commands_to_subdir(directory, templates, force=True)
            assert (directory / PLUGIN.name).is_file() and target.read_bytes() == b"project customization"
            return
    with pytest.raises(ValueError, match="unrecorded cleanup"):
        if destination == CLEANUP_SKILL:
            CodexIntegration().install_skills(project, templates, force=True)
        else:
            install_commands_to_subdir(directory, templates, force=True)
    assert target.read_bytes() == b"project customization" and list(target.parent.iterdir()) == [target]


@pytest.mark.parametrize("case", ["staged", "unstaged", "sibling", "missing-sibling"])
def test_s15b_deleted_parent_file(project, monkeypatch, case):
    from codexspec.installations.upgrade import UnsafeProjectError, apply_plan, prepare_plan

    initial = {".codexspec/scripts/common.sh": b"old"}
    desired = initial | {CLEANUP_SKILL.as_posix(): b"new"}
    _scan_release(project, monkeypatch, initial, desired)
    path = (project / CLEANUP_SKILL).parent
    deleted = path.with_name("unrelated") if case.endswith("sibling") else path
    deleted.parent.mkdir(parents=True)
    deleted.write_bytes(b"business file")
    git(project, "add", "-f", "--", str(deleted))
    git(project, "commit", "-m", "tracked parent")
    deleted.unlink()
    if case == "missing-sibling":
        # The removed directory held an unrelated tracked file, not the planned skill.
        deleted.parent.rmdir()
    if case == "staged":
        git(project, "add", "-u")
    plan = prepare_plan(project, "1.1.0", "codex", "en", desired)
    if case.endswith("sibling"):
        apply_plan(plan)
        assert (project / CLEANUP_SKILL).read_bytes() == b"new"
    else:
        with pytest.raises(UnsafeProjectError, match="deleted"):
            apply_plan(plan)
        assert not path.exists()


@pytest.mark.parametrize("host", ["claude", "codex"])
def test_s15b_managed_direct_repeat(project, monkeypatch, host):
    from codexspec.commands.installer import install_commands_to_subdir
    from codexspec.integrations.codex import CodexIntegration

    initial = {".codexspec/scripts/common.sh": b"old"}
    _scan_release(project, monkeypatch, initial, initial)
    templates = ROOT / "templates/commands"
    for _ in range(2):
        if host == "claude":
            assert install_commands_to_subdir(project / PLUGIN.parent, templates, language="de", force=True)
        else:
            assert CodexIntegration().install_skills(project, templates, language="de", force=True)


def test_feature_cache_publication_and_cleanup_contract():
    commands = {key: " ".join(value.split()) for key, value in rendered().items()}
    for name in ("review-code", "implement-tasks"):
        assert '"uses":[]' in commands[name]
        assert "bind-result" in commands[name] and "standalone/" in commands[name]
        assert "features/<full-feature-name>/" in commands[name]
        assert "automatically protects the feature" not in commands[name]
        assert "Reservations and holds do not block authorized cleanup after a feature merges" in commands[name]
        assert "every input fingerprint in `uses`" not in commands[name]
        assert "cross-feature reads" not in commands[name]
        assert "`producer.json`" in commands[name] and "`producer_version`" in commands[name]
        assert "`installed_version`" in commands[name] and "loaded plugin version" in commands[name]
        assert "Never call `bind-result` for an audit" in commands[name]
    for name in ("review-code", "implement-tasks", "cleanup"):
        assert "Upgrade the cleanup command and its helper" not in commands[name]
    assert "loop.json" in commands["implement-tasks"]
    procedure = (ROOT / "templates/review-code/change-review.md").read_text(encoding="utf-8")
    assert "bind-result" in procedure and "review-origin.json" in procedure
    assert "directly in `rounds/<round>/`" in procedure
    assert "round ID and fingerprint" in commands["implement-tasks"]


def test_feature_cache_resumption_preserves_distinct_results_for_unchanged_content():
    commands = {key: " ".join(value.split()) for key, value in rendered().items()}
    for name in ("review-code", "implement-tasks"):
        in_order(
            commands[name], "prior baseline round ID", "private invocation context", "bind-result", "invoke `finish`"
        )
    workflow = commands["implement-tasks"]
    assert "association from each obligation to its originating round" in workflow
    assert "originating round ID, fingerprint and suggestion ID" in workflow
    in_order(
        workflow,
        "In `rounds`, append each reservation's `round`",
        "`fingerprint`, `verdict` and full `review_scope`",
        "Never replace a previous round",
        "verify the round ID and fingerprint",
        "each obligation's originating result",
        "missing round ID",
        "use a fresh complete review",
    )
    procedure = " ".join((ROOT / "templates/review-code/change-review.md").read_text(encoding="utf-8").split())
    in_order(
        procedure,
        "Never create a fingerprint directory",
        "never substitute another round",
        "only one compatible round",
        "### Incremental Review",
        "baseline round ID",
        "ambiguous match",
        "complete fallback",
        "scope is exactly `incremental baseline`",
    )
    cleanup = commands["cleanup"]
    assert "Releasing a hold reclaims only disposable work" in cleanup
    assert "Approval covers only the exact location" in cleanup


def test_feature_cache_rebuilds_checks_without_incompatible_machine_records():
    workflow = " ".join(rendered()["implement-tasks"].split())
    review = " ".join((ROOT / "templates/review-code/change-review.md").read_text(encoding="utf-8").split())
    for policy in (workflow, review):
        assert "reconstructed checks" in policy
        assert "current review scenarios" in policy
        assert "never synthesize `follow_up.received`" in policy
        assert "blocking coverage gap" in policy
