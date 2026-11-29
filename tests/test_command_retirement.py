"""Behavioral coverage for safe retirement of installed command entries."""

import os
import subprocess

import pytest
from typer.testing import CliRunner

from codexspec import app
from codexspec.commands.installer import install_commands_to_subdir
from codexspec.installations.metadata import METADATA, publish_metadata
from codexspec.installations.retirement import prepare_retirement, retire_entries
from codexspec.installations.upgrade import apply_plan, prepare_plan
from codexspec.integrations.codex import CodexIntegration

CLAUDE = ".claude/commands/codexspec/obsolete-example.md"
CODEX = ".agents/skills/codexspec-obsolete-example/SKILL.md"


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True).stdout


def commit(root):
    git(root, "add", ".")
    git(root, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "fixture")


def write(root, name, data=b"installed command\n"):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init")
    git(root, "config", "core.autocrlf", "false")
    write(root, CLAUDE)
    write(root, CODEX)
    write(root, ".codexspec/config.yml", b"project:\n  ai: both\n")
    publish_metadata(
        root, "0.7.29", "both", "en", {CLAUDE: (root / CLAUDE).read_bytes(), CODEX: (root / CODEX).read_bytes()}
    )
    commit(root)
    return root


def snapshot(root):
    return {str(p.relative_to(root)): p.read_bytes() for p in root.rglob("*") if p.is_file() and ".git" not in p.parts}


@pytest.mark.parametrize("selected", [{"claude"}, {"codex"}, {"claude", "codex"}])
def test_s01_s11_recorded_selected_entries(repo, selected):
    retire_entries(repo, selected)
    assert (repo / CLAUDE).exists() == ("claude" not in selected)
    assert (repo / CODEX).exists() == ("codex" not in selected)
    assert (repo / METADATA).exists()


def test_s02_absent_entries_need_no_git(tmp_path):
    assert prepare_retirement(tmp_path, {"claude", "codex"}) is None
    retire_entries(tmp_path, {"claude", "codex"})


@pytest.mark.parametrize("kind", ["unstaged", "staged", "untracked", "ignored", "assume", "skip"])
def test_s03_s04_preserve_local_content(repo, kind):
    entry = repo / CLAUDE
    if kind in {"untracked", "ignored"}:
        git(repo, "rm", "--cached", CLAUDE)
        git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "untrack")
    if kind == "ignored":
        write(repo, ".gitignore", b".claude/\n")
    if kind in {"assume", "skip"}:
        git(repo, "update-index", "--assume-unchanged" if kind == "assume" else "--skip-worktree", CLAUDE)
    entry.write_bytes(b"user work\n")
    if kind == "staged":
        git(repo, "add", CLAUDE)
    before = snapshot(repo)
    with pytest.raises((ValueError, OSError), match="modification|untracked|ignored"):
        retire_entries(repo, {"claude", "codex"})
    assert snapshot(repo) == before


def test_s04_non_git_preserved(tmp_path):
    entry = write(tmp_path, CLAUDE)
    with pytest.raises((ValueError, OSError)):
        retire_entries(tmp_path, {"claude"})
    assert entry.read_bytes() == b"installed command\n"


@pytest.mark.parametrize("kind", ["symlink", "parent", "hardlink", "directory"])
def test_s05_unsafe_paths_preserved(repo, tmp_path, kind):
    entry = repo / CODEX
    outside = tmp_path / "outside"
    outside.mkdir()
    external = write(outside, "SKILL.md")
    entry.unlink()
    try:
        if kind == "symlink":
            entry.symlink_to(external)
        elif kind == "parent":
            entry.parent.rmdir()
            entry.parent.symlink_to(outside, target_is_directory=True)
        elif kind == "hardlink":
            entry.hardlink_to(external)
        else:
            entry.mkdir()
    except OSError as exc:
        pytest.skip(str(exc))
    with pytest.raises((ValueError, OSError)):
        retire_entries(repo, {"codex"})
    assert external.read_bytes() == b"installed command\n"
    assert os.path.lexists(entry)


def test_s05_reparse_point_refused(repo, monkeypatch):
    from pathlib import Path
    from types import SimpleNamespace

    original = Path.lstat
    parent = (repo / CODEX).parent

    def reparse(path, *args, **kwargs):
        result = original(path, *args, **kwargs)
        if path == parent:
            return SimpleNamespace(st_mode=result.st_mode, st_file_attributes=0x400)
        return result

    monkeypatch.setattr(Path, "lstat", reparse)
    with pytest.raises((ValueError, OSError), match="reparse"):
        prepare_retirement(repo, {"codex"})
    assert (repo / CODEX).read_bytes() == b"installed command\n"


def test_s06_extra_skill_files_survive(repo):
    extra = write(repo, ".agents/skills/codexspec-obsolete-example/custom.txt", b"custom\n")
    retire_entries(repo, {"codex"})
    assert not (repo / CODEX).exists()
    assert extra.read_bytes() == b"custom\n"


def test_s07_changes_after_preparation(repo):
    plan = prepare_retirement(repo, {"claude", "codex"})
    (repo / CODEX).write_bytes(b"new edit\n")
    with pytest.raises(ValueError, match="changed"):
        apply_plan(plan)
    assert (repo / CLAUDE).exists()
    assert (repo / CODEX).read_bytes() == b"new edit\n"


def test_s08_combined_init_refuses_before_writes(repo):
    (repo / CODEX).write_bytes(b"user edit\n")
    before = snapshot(repo)
    result = CliRunner().invoke(app, ["init", str(repo), "--force", "--ai", "both", "--no-git"])
    assert result.exit_code == 1
    assert "SKILL.md" in result.output
    assert snapshot(repo) == before
    assert (repo / METADATA).exists()


def test_s09_scan_retirement(repo):
    desired = {
        ".claude/commands/codexspec/specify.md": b"supported\n",
        ".agents/skills/codexspec-specify/SKILL.md": b"supported\n",
    }
    apply_plan(prepare_plan(repo, "0.7.30", "both", "en", desired))
    assert not (repo / CLAUDE).exists()
    assert not (repo / CODEX).exists()
    assert (repo / METADATA).exists()


@pytest.mark.parametrize("kind", ["edit", "untracked", "symlink"])
def test_s10_scan_refuses_entire_project(repo, tmp_path, kind):
    if kind == "untracked":
        git(repo, "rm", "--cached", CODEX)
        git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "untrack")
    if kind == "symlink":
        (repo / CODEX).unlink()
        target = write(tmp_path, "external")
        try:
            (repo / CODEX).symlink_to(target)
        except OSError as exc:
            pytest.skip(str(exc))
    else:
        (repo / CODEX).write_bytes(b"local\n")
    before = snapshot(repo)
    desired = {".agents/skills/codexspec-specify/SKILL.md": b"supported\n"}
    with pytest.raises((ValueError, OSError)):
        apply_plan(prepare_plan(repo, "0.7.30", "codex", "en", desired))
    assert snapshot(repo) == before


@pytest.mark.parametrize("integration", ["claude", "codex"])
def test_s11_direct_installers_retire(repo, tmp_path, integration):
    templates = tmp_path / "templates"
    templates.mkdir()
    write(templates, "specify.md", b"---\ndescription: Discover requirements\n---\n\n# Discovery\n")
    if integration == "claude":
        install_commands_to_subdir(repo / ".claude/commands/codexspec", templates)
        assert not (repo / CLAUDE).exists()
        assert (repo / CODEX).exists()
    else:
        CodexIntegration().install_skills(repo, templates)
        assert not (repo / CODEX).exists()
        assert (repo / CLAUDE).exists()


@pytest.mark.parametrize("ai", ["claude", "codex", "both"])
def test_s12_fresh_supported_inventory(tmp_path, ai):
    from codexspec.commands.installer import get_commands_metadata

    root = tmp_path / "fresh"
    result = CliRunner().invoke(app, ["init", str(root), "--ai", ai, "--no-git", "--lang", "en"])
    assert result.exit_code == 0, result.output
    expected = {entry["name"] for entry in get_commands_metadata()}
    assert len(expected) == 27
    assert not (root / CLAUDE).exists()
    assert not (root / CODEX).exists()
    if ai in {"claude", "both"}:
        actual = {p.stem for p in (root / ".claude/commands/codexspec").glob("*.md")}
        assert actual == expected
    if ai in {"codex", "both"}:
        actual = {p.parent.name.removeprefix("codexspec-") for p in (root / ".agents/skills").glob("*/SKILL.md")}
        assert actual == expected


@pytest.mark.parametrize("integration", ["claude", "codex"])
def test_s11_direct_installers_preserve_edits(repo, tmp_path, integration):
    name = CLAUDE if integration == "claude" else CODEX
    (repo / name).write_bytes(b"user edit\n")
    templates = tmp_path / "templates"
    templates.mkdir()
    write(templates, "specify.md", b"# Discovery\n")
    before = snapshot(repo)
    with pytest.raises((ValueError, OSError), match="modification"):
        if integration == "claude":
            install_commands_to_subdir(repo / ".claude/commands/codexspec", templates, force=True)
        else:
            CodexIntegration().install_skills(repo, templates, force=True)
    assert snapshot(repo) == before


def test_s08_declining_claude_update_preserves_entry(repo, monkeypatch):
    monkeypatch.chdir(repo)
    before = (repo / CLAUDE).read_bytes()
    result = CliRunner().invoke(app, ["init", ".", "--ai", "claude", "--no-git"], input="n\nn\n")
    assert (repo / CLAUDE).read_bytes() == before
    assert result.exit_code == 1
    assert "incomplete" in result.output.lower()
    assert (repo / METADATA).exists()


@pytest.mark.parametrize("kind", ["missing", "invalid"])
@pytest.mark.parametrize("operation", ["init", "scan"])
def test_s15_existing_metadata_failure_is_no_write(repo, kind, operation):
    metadata = repo / METADATA
    if kind == "missing":
        metadata.unlink()
    else:
        metadata.write_bytes(b"{invalid")
    before = snapshot(repo)
    if operation == "init":
        result = CliRunner().invoke(app, ["init", str(repo), "--force", "--ai", "both"])
        assert result.exit_code != 0
    else:
        with pytest.raises(ValueError):
            prepare_plan(repo, "0.7.30", "both", "en", {".codexspec/scripts/current.sh": b"new"})
    assert snapshot(repo) == before


def test_s16_manifest_changed_after_preparation(repo):
    plan = prepare_retirement(repo, {"claude", "codex"})
    (repo / METADATA).write_bytes(b"changed manifest")
    before = snapshot(repo)
    with pytest.raises(ValueError, match="changed"):
        apply_plan(plan)
    assert snapshot(repo) == before


def test_s17_unrecorded_custom_entry_survives(repo):
    custom = write(repo, ".claude/commands/codexspec/custom.md", b"my custom command")
    retire_entries(repo, {"claude"})
    assert custom.read_bytes() == b"my custom command"
    assert not (repo / CLAUDE).exists()
    assert (repo / CODEX).exists()


def test_s01_init_records_complete_reconciliation(repo):
    from codexspec.installations.metadata import inspect_installation

    result = CliRunner().invoke(app, ["init", str(repo), "--force", "--ai", "both", "--no-git"])
    assert result.exit_code == 0, result.output
    assert not (repo / CLAUDE).exists()
    assert not (repo / CODEX).exists()
    assert inspect_installation(repo).state == "consistent"


@pytest.mark.parametrize("failure", ["copy", "delete", "metadata_change"])
def test_s18_init_failure_does_not_publish_success(repo, monkeypatch, failure):
    from pathlib import Path

    before = (repo / METADATA).read_bytes()
    original_write = Path.write_text
    original_unlink = Path.unlink
    injected = before + b" "

    def write(path, *args, **kwargs):
        if path == repo / ".claude/commands/codexspec/specify.md":
            if failure == "copy":
                raise OSError("copy denied")
            if failure == "metadata_change":
                (repo / METADATA).write_bytes(injected)
        return original_write(path, *args, **kwargs)

    def unlink(path, *args, **kwargs):
        if path == repo / CODEX and failure == "delete":
            raise OSError("delete denied")
        return original_unlink(path, *args, **kwargs)

    monkeypatch.setattr(Path, "write_text", write)
    monkeypatch.setattr(Path, "unlink", unlink)
    result = CliRunner().invoke(app, ["init", str(repo), "--force", "--ai", "both", "--no-git"])
    assert result.exit_code != 0
    assert (repo / METADATA).read_bytes() == (injected if failure == "metadata_change" else before)


@pytest.mark.parametrize("change", ["unstaged", "staged", "untracked"])
def test_s16_modified_ownership_record_refuses_before_deletion(repo, change):
    metadata = repo / METADATA
    metadata.write_bytes(metadata.read_bytes() + b" ")
    if change == "staged":
        git(repo, "add", METADATA)
    elif change == "untracked":
        git(repo, "rm", "--cached", METADATA)
        git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "untrack record")
    before = snapshot(repo)
    with pytest.raises(ValueError, match="modification|untracked"):
        retire_entries(repo, {"claude", "codex"})
    assert snapshot(repo) == before


def test_s09_previous_caller_retires_recorded_entries(repo):
    import base64
    import importlib.util
    import json
    import sys
    from pathlib import Path

    from codexspec.installations.metadata import inspect_installation
    from codexspec.installations.release import validate_worker_result
    from codexspec.installations.render import render_installation

    name = "codexspec.installations.compatibility_fixture"
    spec = importlib.util.spec_from_file_location(name, Path(__file__).parent / "fixtures/installation_upgrade_v1.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
        rendered = render_installation(repo, "both", "en")
        wire = json.dumps(
            {
                "protocol": 1,
                "version": "0.7.30",
                "files": {path: base64.b64encode(content).decode("ascii") for path, content in rendered.items()},
            }
        ).encode()
        files = validate_worker_result(wire, "0.7.30")
        module.apply_plan(module.prepare_plan(repo, "0.7.30", "both", "en", files))
        assert not (repo / CLAUDE).exists()
        assert not (repo / CODEX).exists()
        assert inspect_installation(repo).state == "consistent"
        assert inspect_installation(repo).version == "0.7.30"
    finally:
        del sys.modules[name]


def test_s02_absent_recorded_entries_need_no_git(tmp_path):
    entry = write(tmp_path, CLAUDE)
    publish_metadata(tmp_path, "0.7.29", "claude", "en", {CLAUDE: entry.read_bytes()})
    entry.unlink()
    before = snapshot(tmp_path)
    assert prepare_retirement(tmp_path, {"claude"}) is None
    retire_entries(tmp_path, {"claude"})
    assert snapshot(tmp_path) == before
