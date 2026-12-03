"""Tests for scripts/powershell/create-new-feature.ps1."""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.skipif(
    sys.platform != "win32",
    reason="PowerShell tests only run on Windows",
)
class TestCreateNewFeature:
    """Tests for create-new-feature.ps1 script."""

    @pytest.fixture(autouse=True)
    def explicit_legacy_optout(self, request):
        """Existing cases exercise the intentionally preserved in-place mode."""
        for name in ("temp_codexspec_project", "temp_codexspec_git_project"):
            if name in request.fixturenames:
                project = request.getfixturevalue(name)
                config = project / ".codexspec/config.yml"
                config.write_text(config.read_text() + "workflow:\n  worktrees: false\n")

    def test_help_flag(self, powershell_scripts_dir: Path, tmp_path: Path):
        """-Help displays the current command interface."""
        script_path = powershell_scripts_dir / "create-new-feature.ps1"
        result = subprocess.run(
            ["pwsh", "-File", str(script_path), "-Help"],
            capture_output=True,
            text=True,
            cwd=tmp_path,
        )
        assert result.returncode == 0
        assert "Usage:" in result.stdout
        assert "-Json" in result.stdout
        assert "-ShortName" in result.stdout

    def test_requires_description(self, powershell_scripts_dir: Path, tmp_path: Path):
        """Reports error when description is missing."""
        script_path = powershell_scripts_dir / "create-new-feature.ps1"
        result = subprocess.run(
            ["pwsh", "-File", str(script_path)],
            capture_output=True,
            text=True,
            cwd=tmp_path,
        )
        assert result.returncode != 0

    def test_rejects_short_name_without_ascii_alphanumerics(
        self,
        powershell_scripts_dir: Path,
        temp_codexspec_project: Path,
    ):
        """A custom short name must retain an ASCII letter or digit."""
        script_path = powershell_scripts_dir / "create-new-feature.ps1"
        result = subprocess.run(
            [
                "pwsh",
                "-File",
                str(script_path),
                "-ShortName",
                "纯中文功能",
                "Chinese feature description",
            ],
            capture_output=True,
            text=True,
            cwd=temp_codexspec_project,
        )

        assert result.returncode != 0
        assert "ASCII letters or numbers" in f"{result.stdout}\n{result.stderr}"
        specs_dir = temp_codexspec_project / ".codexspec" / "specs"
        assert not specs_dir.exists() or not any(specs_dir.iterdir())

    def test_creates_timestamp_feature_dir(
        self,
        powershell_scripts_dir: Path,
        temp_codexspec_project: Path,
    ):
        """Creates a feature directory using the timestamp contract."""
        script_path = powershell_scripts_dir / "create-new-feature.ps1"
        result = subprocess.run(
            ["pwsh", "-File", str(script_path), "user authentication"],
            capture_output=True,
            text=True,
            cwd=temp_codexspec_project,
        )
        assert result.returncode == 0

        specs_dir = temp_codexspec_project / ".codexspec" / "specs"
        feature_dirs = list(specs_dir.glob("20??-????-??????-user-authentication"))
        assert len(feature_dirs) == 1
        assert (feature_dirs[0] / "requirements.md").exists()

    def test_json_output(self, powershell_scripts_dir: Path, temp_codexspec_project: Path):
        """-Json outputs the generated feature ID and paths."""
        script_path = powershell_scripts_dir / "create-new-feature.ps1"
        result = subprocess.run(
            ["pwsh", "-File", str(script_path), "-Json", "json test feature"],
            capture_output=True,
            text=True,
            cwd=temp_codexspec_project,
        )
        assert result.returncode == 0

        output = json.loads(result.stdout)
        assert re.fullmatch(r"\d{4}-\d{4}-\d{4}[a-z0-9]{2}", output["FEATURE_ID"])
        assert output["BRANCH_NAME"].startswith(f"{output['FEATURE_ID']}-")
        assert "REQUIREMENTS_FILE" in output
        assert "SPEC_FILE" not in output
        assert Path(output["REQUIREMENTS_FILE"]).exists()

    def test_initializes_requirements_template_metadata(
        self,
        powershell_scripts_dir: Path,
        temp_codexspec_project: Path,
    ):
        """Copied requirements templates contain the generated feature metadata."""
        template_source = Path(__file__).parents[3] / "templates" / "docs" / "requirements-template.md"
        template_dir = temp_codexspec_project / ".codexspec" / "templates" / "docs"
        template_dir.mkdir(parents=True)
        (template_dir / "requirements-template.md").write_text(
            template_source.read_text(encoding="utf-8"),
            encoding="utf-8",
        )

        script_path = powershell_scripts_dir / "create-new-feature.ps1"
        result = subprocess.run(
            ["pwsh", "-File", str(script_path), "-Json", "-ShortName", "Test Feature", "Description"],
            capture_output=True,
            text=True,
            cwd=temp_codexspec_project,
        )

        assert result.returncode == 0
        output = json.loads(result.stdout)
        content = Path(output["REQUIREMENTS_FILE"]).read_text(encoding="utf-8")
        assert "# Confirmed Requirements: test-feature" in content
        assert f"**Feature ID**: `{output['FEATURE_ID']}`" in content
        assert "[FEATURE NAME]" not in content
        assert "[feature-id]" not in content
        assert "[DATE]" in content

    def test_short_name(self, powershell_scripts_dir: Path, temp_codexspec_project: Path):
        """-ShortName provides the branch suffix."""
        script_path = powershell_scripts_dir / "create-new-feature.ps1"
        result = subprocess.run(
            [
                "pwsh",
                "-File",
                str(script_path),
                "-ShortName",
                "custom-auth",
                "user authentication system",
            ],
            capture_output=True,
            text=True,
            cwd=temp_codexspec_project,
        )
        assert result.returncode == 0
        branch_line = next(line for line in result.stdout.splitlines() if line.startswith("BRANCH_NAME:"))
        assert re.search(
            r"\d{4}-\d{4}-\d{4}[a-z0-9]{2}-custom-auth$",
            branch_line,
        )

    def test_creates_git_branch(
        self,
        powershell_scripts_dir: Path,
        temp_codexspec_git_project: Path,
    ):
        """Creates and checks out the generated feature branch."""
        script_path = powershell_scripts_dir / "create-new-feature.ps1"
        result = subprocess.run(
            ["pwsh", "-File", str(script_path), "git test feature"],
            capture_output=True,
            text=True,
            cwd=temp_codexspec_git_project,
        )
        assert result.returncode == 0

        branch_result = subprocess.run(
            ["git", "branch", "--show-current"],
            capture_output=True,
            text=True,
            cwd=temp_codexspec_git_project,
        )
        assert re.fullmatch(
            r"\d{4}-\d{4}-\d{4}[a-z0-9]{2}-git-test-feature\n?",
            branch_result.stdout,
        )

    def test_output_contains_feature_id(
        self,
        powershell_scripts_dir: Path,
        temp_codexspec_project: Path,
    ):
        """Text output includes the generated feature ID."""
        script_path = powershell_scripts_dir / "create-new-feature.ps1"
        result = subprocess.run(
            ["pwsh", "-File", str(script_path), "output test"],
            capture_output=True,
            text=True,
            cwd=temp_codexspec_project,
        )
        assert result.returncode == 0
        assert "BRANCH_NAME:" in result.stdout
        assert "REQUIREMENTS_FILE:" in result.stdout
        assert "SPEC_FILE:" not in result.stdout
        assert re.search(
            r"FEATURE_ID: \d{4}-\d{4}-\d{4}[a-z0-9]{2}",
            result.stdout,
        )

    def test_truncates_long_branch_name(
        self,
        powershell_scripts_dir: Path,
        temp_codexspec_project: Path,
    ):
        """Truncation reserves space for the complete timestamp ID."""
        script_path = powershell_scripts_dir / "create-new-feature.ps1"
        long_short_name = "a" * 300
        result = subprocess.run(
            [
                "pwsh",
                "-File",
                str(script_path),
                "-ShortName",
                long_short_name,
                "long feature",
            ],
            capture_output=True,
            text=True,
            cwd=temp_codexspec_project,
        )
        assert result.returncode == 0
        branch_line = next(line for line in result.stdout.splitlines() if line.startswith("BRANCH_NAME:"))
        branch_name = branch_line.split(": ", 1)[1]
        assert len(branch_name) <= 244


def test_long_feature_name_reserves_and_releases_marker(tmp_path, powershell_scripts_dir, pwsh_available):
    if not pwsh_available:
        pytest.skip("PowerShell runtime is unavailable")
    from tests.automation_test_support import git, make_repo

    repo = make_repo(tmp_path / "project")
    # Exercise the component limit without Git for Windows' separate full-path cap.
    git(repo, "config", "core.longpaths", "true")
    (repo / ".codexspec").mkdir()
    (repo / ".codexspec/config.yml").write_text("workflow:\n  worktrees: false\n", encoding="utf-8")
    # Include PowerShell cold startup on loaded hosts in the integration budget.
    result = subprocess.run(
        [
            "pwsh",
            "-NoProfile",
            "-File",
            str(powershell_scripts_dir / "create-new-feature.ps1"),
            "-Json",
            "-ShortName",
            "a" * 300,
            "long feature",
        ],
        cwd=repo,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    data = json.loads(result.stdout)
    assert len(data["BRANCH_NAME"]) == 244
    entries = list((repo / ".codexspec/specs").iterdir())
    assert [entry.name for entry in entries] == [data["BRANCH_NAME"]]
    assert (entries[0] / "requirements.md").is_file()


@pytest.mark.parametrize(
    "case",
    [
        "new",
        "empty-directory",
        "existing-record",
        "existing-branch",
        "checkout-failure",
        "concurrent",
        "linked-parent",
        "junction-parent",
    ],
)
def test_exclusive_creation_and_native_failure(tmp_path, powershell_scripts_dir, pwsh_available, case):
    if not pwsh_available:
        pytest.skip("PowerShell runtime is unavailable")
    from tests.automation_test_support import git, make_repo

    repo = make_repo(tmp_path / "project")
    (repo / ".codexspec/specs").mkdir(parents=True)
    (repo / ".codexspec/config.yml").write_text("workflow:\n  worktrees: false\n")
    identity = "2026-1202-1200aa-fixture"
    destination = repo / ".codexspec/specs" / identity
    if case in ("empty-directory", "existing-record"):
        destination.mkdir()
    if case == "existing-record":
        (destination / "requirements.md").write_text("confirmed record\n")
    if case == "existing-branch":
        git(repo, "branch", identity)
    if case in ("linked-parent", "junction-parent"):
        if case == "junction-parent" and os.name != "nt":
            pytest.skip("Windows directory junction case")
        outside = tmp_path / "outside"
        outside.mkdir()
        (repo / ".codexspec/specs").rmdir()
        if case == "junction-parent":
            linked = subprocess.run(
                ["cmd", "/c", "mklink", "/J", str(repo / ".codexspec/specs"), str(outside)],
                capture_output=True,
                text=True,
            )
            assert linked.returncode == 0, linked.stderr
        else:
            try:
                (repo / ".codexspec/specs").symlink_to(outside, target_is_directory=True)
            except OSError:
                pytest.skip("Creating a directory symlink is unavailable")
    original_branch = git(repo, "branch", "--show-current").stdout.strip()
    harness = tmp_path / "invoke-creation.ps1"
    harness.write_text(
        r"""param([string] $FeatureScript, [string] $Case, [string] $Trace)
$ErrorActionPreference = "Stop"
function Get-Date { param([string] $Format); "2026-1202-1200" }
function Get-Random { param([int] $Maximum); 0 }
if ($Case -eq "checkout-failure") {
    $global:FixtureRealGit = (Get-Command git).Source
    $global:FixtureTrace = $Trace
    function git {
        if ($args[0] -eq "checkout" -and $args[1] -eq "-b") {
            [IO.File]::WriteAllText($global:FixtureTrace, "checkout reached")
            Set-Variable -Name LASTEXITCODE -Value 128 -Scope 1
            return
        }
        & $global:FixtureRealGit @args
        Set-Variable -Name LASTEXITCODE -Value $global:LASTEXITCODE -Scope 1
    }
}
& $FeatureScript -ShortName fixture -Json "fixture"
exit $LASTEXITCODE
""",
        encoding="utf-8",
    )
    trace = tmp_path / "checkout-trace.txt"
    if case == "concurrent":
        command = [
            "pwsh",
            "-NoProfile",
            "-File",
            str(harness),
            str(powershell_scripts_dir / "create-new-feature.ps1"),
            case,
            str(trace),
        ]
        processes = [
            subprocess.Popen(command, cwd=repo, stdout=subprocess.PIPE, stderr=subprocess.PIPE) for _ in range(2)
        ]
        try:
            for process in processes:
                process.communicate(timeout=120)
        finally:
            for process in processes:
                if process.poll() is None:
                    process.kill()
                process.communicate()
        assert sorted(process.returncode for process in processes) == [0, 1]
        assert (destination / "requirements.md").is_file()
        return
    # Include PowerShell cold startup on loaded hosts in the integration budget.
    result = subprocess.run(
        [
            "pwsh",
            "-NoProfile",
            "-File",
            str(harness),
            str(powershell_scripts_dir / "create-new-feature.ps1"),
            case,
            str(trace),
        ],
        cwd=repo,
        capture_output=True,
        text=True,
        timeout=120,
    )
    if case == "checkout-failure":
        assert trace.read_text() == "checkout reached"
    if case in ("linked-parent", "junction-parent"):
        assert result.returncode != 0
        assert list(outside.iterdir()) == []
        return
    if case == "new":
        assert result.returncode == 0, result.stdout + result.stderr
        assert (destination / "requirements.md").is_file()
        assert git(repo, "branch", "--show-current").stdout.strip() == identity
    else:
        assert result.returncode != 0, result.stdout + result.stderr
        assert git(repo, "branch", "--show-current").stdout.strip() == original_branch
        if case == "existing-record":
            assert (destination / "requirements.md").read_text() == "confirmed record\n"
        else:
            assert not (destination / "requirements.md").exists()
