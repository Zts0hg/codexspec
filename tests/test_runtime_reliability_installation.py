"""Installed direct invocations exercise permissions as well as script bytes."""

import os
import subprocess
from pathlib import Path

import pytest
from typer.testing import CliRunner

from codexspec import app
from tests.automation_test_support import git, make_repo

ROOT = Path(__file__).resolve().parents[1]
ENTRIES = ("create-new-feature.sh", "check-prerequisites.sh", "review-context.sh")


@pytest.mark.skipif(os.name == "nt", reason="POSIX executable permission contract")
@pytest.mark.parametrize("update", [False, True])
def test_installed_entry_permissions_and_real_invocations(tmp_path, update):
    repo = make_repo(tmp_path / "project")
    runner = CliRunner()
    args = ["init", str(repo), "--force", "--ai", "codex", "--lang", "en", "--no-git"]
    result = runner.invoke(app, args)
    assert result.exit_code == 0, result.output
    sentinel = repo / ".codexspec/specs/existing-record.md"
    sentinel.write_text("user-authored record\n", encoding="utf-8")
    if update:
        for name in ENTRIES:
            (repo / ".codexspec/scripts" / name).chmod(0o644)
        result = runner.invoke(app, args)
        assert result.exit_code == 0, result.output
    assert sentinel.read_text() == "user-authored record\n"
    for name in ENTRIES:
        installed = repo / ".codexspec/scripts" / name
        assert os.access(installed, os.X_OK), name
        assert installed.read_bytes() == (ROOT / "scripts/bash" / name).read_bytes()
    feature = "2026-1202-1200aa-permission-fixture"
    git(repo, "checkout", "-b", feature)
    directory = repo / ".codexspec/specs" / feature
    directory.mkdir()
    (directory / "spec.md").write_text("fixture\n")
    commands = [
        ["create-new-feature.sh", "--help"],
        ["check-prerequisites.sh", "--json", "--paths-only"],
        ["review-context.sh", "--uncommitted"],
    ]
    for name, *options in commands:
        result = subprocess.run(
            [str(repo / ".codexspec/scripts" / name), *options],
            cwd=repo,
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert result.returncode == 0, result.stdout + result.stderr
