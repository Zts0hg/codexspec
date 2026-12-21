"""Tests for the command installer module."""

from pathlib import Path

import pytest

from codexspec.commands.installer import (
    COMMANDS_SUBDIR,
    OLD_COMMAND_PREFIX,
    detect_old_structure,
    get_commands_metadata,
    install_commands_to_subdir,
    migrate_old_commands,
    should_update_commands,
)

ROOT = Path(__file__).parent.parent.parent
COMMANDS = ROOT / "templates" / "commands"


class TestConstants:
    """Tests for module constants."""

    def test_commands_subdir_value(self) -> None:
        """COMMANDS_SUBDIR should be 'codexspec'."""
        assert COMMANDS_SUBDIR == "codexspec"

    def test_old_command_prefix_value(self) -> None:
        """OLD_COMMAND_PREFIX should be 'codexspec.'."""
        assert OLD_COMMAND_PREFIX == "codexspec."


class TestGetCommandsMetadata:
    """Tests for get_commands_metadata function."""

    def test_returns_list(self) -> None:
        """Should return a list."""
        result = get_commands_metadata()
        assert isinstance(result, list)

    def test_returns_correct_count(self) -> None:
        """Should return 28 commands (13 core + 9 enhanced + 4 git + 1 review + 1 utility)."""
        result = get_commands_metadata()
        assert len(result) == 28

    def test_core_commands_count(self) -> None:
        """Should have 13 core commands."""
        result = get_commands_metadata()
        core_commands = [c for c in result if c["category"] == "core"]
        assert len(core_commands) == 13

    def test_blueprint_and_auto_dev_registered_as_core(self) -> None:
        by_name = {command["name"]: command for command in get_commands_metadata()}
        for name in ("blueprint", "auto-dev"):
            assert by_name[name]["category"] == "core"
            assert by_name[name]["file_name"] == f"{name}.md"

    def test_spec_to_design_and_review_design_registered(self) -> None:
        """S3.1.1: both new design-stage commands are registered as core."""
        by_name = {c["name"]: c for c in get_commands_metadata()}
        for name, file_name in (
            ("spec-to-design", "spec-to-design.md"),
            ("review-design", "review-design.md"),
        ):
            assert name in by_name
            assert by_name[name]["category"] == "core"
            assert by_name[name]["file_name"] == file_name

    def test_design_commands_placed_in_chain_order(self) -> None:
        """S3.1.2: design commands sit in chain order within core."""
        names = [c["name"] for c in get_commands_metadata()]
        assert names.index("generate-spec") < names.index("spec-to-design") < names.index("design-to-plan")
        assert names.index("review-spec") < names.index("review-design") < names.index("review-plan")

    def test_enhanced_commands_count(self) -> None:
        """Should have 9 enhanced commands."""
        result = get_commands_metadata()
        enhanced_commands = [c for c in result if c["category"] == "enhanced"]
        assert len(enhanced_commands) == 9

    def test_onboard_registered(self) -> None:
        """S2.1: onboard is registered as an enhanced-family command."""
        by_name = {c["name"]: c for c in get_commands_metadata()}
        assert "onboard" in by_name
        assert by_name["onboard"]["category"] == "enhanced"
        assert by_name["onboard"]["file_name"] == "onboard.md"
        assert by_name["onboard"]["display_name"] == "/codexspec:onboard"

    def test_onboard_in_enhanced_group_after_evolve(self) -> None:
        """S2.3: onboard sits within the enhanced group, adjacent to the distill/evolve family."""
        result = get_commands_metadata()
        names = [c["name"] for c in result]
        assert result[names.index("onboard")]["category"] == "enhanced"
        assert names.index("evolve") < names.index("onboard")

    def test_reverse_spec_registered(self) -> None:
        """T3.1-S3: reverse-spec is registered as an enhanced-family command."""
        by_name = {c["name"]: c for c in get_commands_metadata()}
        assert "reverse-spec" in by_name
        assert by_name["reverse-spec"]["category"] == "enhanced"
        assert by_name["reverse-spec"]["file_name"] == "reverse-spec.md"
        assert by_name["reverse-spec"]["display_name"] == "/codexspec:reverse-spec"

    def test_reverse_spec_in_enhanced_group_adjacent_to_onboard(self) -> None:
        """T3.1-S3: reverse-spec sits within the enhanced group, next to onboard."""
        result = get_commands_metadata()
        names = [c["name"] for c in result]
        assert result[names.index("reverse-spec")]["category"] == "enhanced"
        assert abs(names.index("reverse-spec") - names.index("onboard")) == 1

    def test_git_commands_count(self) -> None:
        """Should have 4 git commands."""
        result = get_commands_metadata()
        git_commands = [c for c in result if c["category"] == "git"]
        assert len(git_commands) == 4

    def test_release_notes_registered(self) -> None:
        """release-notes is registered as a git-family command."""
        by_name = {c["name"]: c for c in get_commands_metadata()}
        assert "release-notes" in by_name
        assert by_name["release-notes"]["category"] == "git"
        assert by_name["release-notes"]["file_name"] == "release-notes.md"

    def test_release_notes_placed_after_pr(self) -> None:
        """release-notes sits after pr within the git group."""
        names = [c["name"] for c in get_commands_metadata()]
        assert names.index("pr") < names.index("release-notes")

    def test_review_commands_count(self) -> None:
        """Should have 1 review command."""
        result = get_commands_metadata()
        review_commands = [c for c in result if c["category"] == "review"]
        assert len(review_commands) == 1

    def test_utility_commands_count(self) -> None:
        """Should have one utility command."""
        result = get_commands_metadata()
        utility_commands = [c for c in result if c["category"] == "utility"]
        assert len(utility_commands) == 1

    def test_metadata_structure(self) -> None:
        """Each command should have all required fields."""
        result = get_commands_metadata()
        required_fields = {"name", "display_name", "description", "category", "file_name"}
        for cmd in result:
            assert set(cmd.keys()) == required_fields

    def test_display_name_format(self) -> None:
        """Display names should start with /codexspec:"""
        result = get_commands_metadata()
        for cmd in result:
            assert cmd["display_name"].startswith("/codexspec:")

    def test_sorted_by_category(self) -> None:
        """Commands should be sorted core -> enhanced -> git -> review -> utility."""
        result = get_commands_metadata()
        categories = [c["category"] for c in result]
        # Find the index of each category section
        core_idx = categories.index("core")
        enhanced_idx = categories.index("enhanced")
        git_idx = categories.index("git")
        review_idx = categories.index("review")
        utility_idx = categories.index("utility")
        # Core should come before enhanced, enhanced before git, git before review, review before utility
        assert core_idx < enhanced_idx < git_idx < review_idx < utility_idx

    def test_matches_template_directory(self) -> None:
        """Metadata must cover exactly the set of distributed templates.

        Drift invariant: every *.md file shipped under templates/commands/
        must have a corresponding entry in get_commands_metadata(), and
        every metadata entry must point at an existing template file.
        This prevents the post-init display from silently omitting newly
        added commands (or advertising removed ones).
        """
        templates_dir = Path(__file__).parent.parent.parent / "templates" / "commands"
        assert templates_dir.exists(), f"Templates directory not found: {templates_dir}"

        template_files = {p.name for p in templates_dir.glob("*.md")}
        metadata_files = {cmd["file_name"] for cmd in get_commands_metadata()}

        missing_from_metadata = template_files - metadata_files
        missing_from_templates = metadata_files - template_files

        assert not missing_from_metadata, (
            f"Templates exist but are missing from get_commands_metadata(): {missing_from_metadata}"
        )
        assert not missing_from_templates, f"Metadata references templates that do not exist: {missing_from_templates}"


class TestDetectOldStructure:
    """Tests for detect_old_structure function."""

    def test_empty_directory(self, tmp_path: Path) -> None:
        """Should return empty list if no commands directory exists."""
        result = detect_old_structure(tmp_path)
        assert result == []

    def test_no_old_commands(self, tmp_path: Path) -> None:
        """Should return empty list if no old structure files exist."""
        commands_dir = tmp_path / "commands"
        commands_dir.mkdir()
        # Create a non-codexspec file
        (commands_dir / "custom.md").write_text("# Custom")
        # Create a subdirectory (should be ignored)
        (commands_dir / "codexspec").mkdir()

        result = detect_old_structure(tmp_path)
        assert result == []

    def test_detects_old_commands(self, tmp_path: Path) -> None:
        """Should detect files with codexspec. prefix."""
        commands_dir = tmp_path / "commands"
        commands_dir.mkdir()
        # Create old structure files
        old_file1 = commands_dir / "codexspec.constitution.md"
        old_file2 = commands_dir / "codexspec.specify.md"
        old_file1.write_text("# Constitution")
        old_file2.write_text("# Specify")

        result = detect_old_structure(tmp_path)
        assert len(result) == 2
        assert old_file1 in result
        assert old_file2 in result

    def test_ignores_subdirectory_files(self, tmp_path: Path) -> None:
        """Should not detect files in subdirectories."""
        commands_dir = tmp_path / "commands"
        commands_dir.mkdir()
        subdir = commands_dir / "codexspec"
        subdir.mkdir()
        # Create file in subdirectory
        (subdir / "codexspec.test.md").write_text("# Test")
        # Create old structure file in root
        old_file = commands_dir / "codexspec.constitution.md"
        old_file.write_text("# Constitution")

        result = detect_old_structure(tmp_path)
        assert len(result) == 1
        assert old_file in result

    def test_returns_sorted_list(self, tmp_path: Path) -> None:
        """Should return sorted list of paths."""
        commands_dir = tmp_path / "commands"
        commands_dir.mkdir()
        # Create files in non-alphabetical order
        (commands_dir / "codexspec.z-spec.md").write_text("# Z")
        (commands_dir / "codexspec.a-spec.md").write_text("# A")

        result = detect_old_structure(tmp_path)
        names = [p.name for p in result]
        assert names == sorted(names)


class TestMigrateOldCommands:
    """Tests for migrate_old_commands function."""

    def test_empty_list_returns_true(self, tmp_path: Path) -> None:
        """Should return True if no files to migrate."""
        result = migrate_old_commands(tmp_path, [])
        assert result is True

    def test_migrates_files(self, tmp_path: Path) -> None:
        """Should move old files to new subdirectory."""
        commands_dir = tmp_path / "commands"
        commands_dir.mkdir()
        # Create old files
        old_file = commands_dir / "codexspec.constitution.md"
        old_file.write_text("# Old Constitution")

        result = migrate_old_commands(tmp_path, [old_file])

        assert result is True
        # Old file should be gone
        assert not old_file.exists()
        # New file should exist
        new_file = commands_dir / COMMANDS_SUBDIR / "constitution.md"
        assert new_file.exists()
        assert new_file.read_text() == "# Old Constitution"

    def test_preserves_content(self, tmp_path: Path) -> None:
        """Should preserve file content during migration."""
        commands_dir = tmp_path / "commands"
        commands_dir.mkdir()
        original_content = "# My Custom Constitution\n\nCustom content here."
        old_file = commands_dir / "codexspec.constitution.md"
        old_file.write_text(original_content)

        migrate_old_commands(tmp_path, [old_file])

        new_file = commands_dir / COMMANDS_SUBDIR / "constitution.md"
        assert new_file.read_text() == original_content

    def test_creates_target_directory(self, tmp_path: Path) -> None:
        """Should create target directory if it doesn't exist."""
        commands_dir = tmp_path / "commands"
        commands_dir.mkdir()
        old_file = commands_dir / "codexspec.test.md"
        old_file.write_text("# Test")

        result = migrate_old_commands(tmp_path, [old_file])

        assert result is True
        assert (commands_dir / COMMANDS_SUBDIR).exists()

    def test_handles_multiple_files(self, tmp_path: Path) -> None:
        """Should migrate multiple files."""
        commands_dir = tmp_path / "commands"
        commands_dir.mkdir()
        files = []
        for name in ["constitution", "specify", "plan-to-tasks"]:
            f = commands_dir / f"codexspec.{name}.md"
            f.write_text(f"# {name}")
            files.append(f)

        result = migrate_old_commands(tmp_path, files)

        assert result is True
        for name in ["constitution", "specify", "plan-to-tasks"]:
            assert not (commands_dir / f"codexspec.{name}.md").exists()
            assert (commands_dir / COMMANDS_SUBDIR / f"{name}.md").exists()


class TestInstallCommandsToSubdir:
    """Tests for install_commands_to_subdir function."""

    def test_returns_zero_if_no_templates(self, tmp_path: Path) -> None:
        """Should return 0 if templates directory doesn't exist."""
        result = install_commands_to_subdir(tmp_path, tmp_path / "nonexistent")
        assert result == 0

    def test_installs_templates(self, tmp_path: Path) -> None:
        """Should copy template files to target directory."""
        # Create mock templates
        templates_dir = tmp_path / "templates"
        templates_dir.mkdir()
        (templates_dir / "constitution.md").write_text("# Constitution")
        (templates_dir / "specify.md").write_text("# Specify")

        target_dir = tmp_path / "target"
        result = install_commands_to_subdir(target_dir, templates_dir)

        assert result == 2
        assert (target_dir / "constitution.md").exists()
        assert (target_dir / "specify.md").exists()

    def test_skips_existing_without_force(self, tmp_path: Path) -> None:
        """Should skip existing files if force=False."""
        templates_dir = tmp_path / "templates"
        templates_dir.mkdir()
        (templates_dir / "constitution.md").write_text("# New Constitution")

        target_dir = tmp_path / "target"
        target_dir.mkdir()
        (target_dir / "constitution.md").write_text("# Old Constitution")

        result = install_commands_to_subdir(target_dir, templates_dir, force=False)

        assert result == 0
        assert (target_dir / "constitution.md").read_text() == "# Old Constitution"

    def test_overwrites_with_force(self, tmp_path: Path) -> None:
        """Should overwrite existing files if force=True."""
        templates_dir = tmp_path / "templates"
        templates_dir.mkdir()
        (templates_dir / "constitution.md").write_text("# New Constitution")

        target_dir = tmp_path / "target"
        target_dir.mkdir()
        (target_dir / "constitution.md").write_text("# Old Constitution")

        result = install_commands_to_subdir(target_dir, templates_dir, force=True)

        assert result == 1
        assert (target_dir / "constitution.md").read_text() == "# New Constitution"

    def test_creates_target_directory(self, tmp_path: Path) -> None:
        """Should create target directory if it doesn't exist."""
        templates_dir = tmp_path / "templates"
        templates_dir.mkdir()
        (templates_dir / "test.md").write_text("# Test")

        target_dir = tmp_path / "new" / "target"
        result = install_commands_to_subdir(target_dir, templates_dir)

        assert result == 1
        assert target_dir.exists()

    def test_review_code_preserves_claude_frontmatter_and_executable_paths(self, tmp_path: Path) -> None:
        """Claude keeps native metadata and receives no unresolved script token."""
        target_dir = tmp_path / "commands"

        result = install_commands_to_subdir(target_dir, COMMANDS)

        assert result > 0
        content = (target_dir / "review-code.md").read_text(encoding="utf-8")
        assert "description: Review Git changes for merge readiness" in content
        assert "argument-hint:" in content
        assert "scripts:" in content
        assert "sh: .codexspec/scripts/review-context.sh" in content
        assert "ps: .codexspec/scripts/review-context.ps1" in content
        assert "$ARGUMENTS" in content
        assert "/codexspec:review-code --audit {paths}" in content
        assert "{SCRIPT}" not in content
        assert "missing resolver" in content
        assert "unsupported schema" in content
        assert "INCONCLUSIVE" in content


class TestShouldUpdateCommands:
    """Tests for should_update_commands function."""

    def test_returns_false_if_not_exists(self, tmp_path: Path) -> None:
        """Should return False if subdirectory doesn't exist."""
        # tmp_path is .codexspec, need to check .claude/commands/codexspec
        result = should_update_commands(tmp_path)
        assert result is False

    def test_returns_true_if_exists(self, tmp_path: Path) -> None:
        """Should return True if subdirectory exists."""
        # Create the expected directory structure
        claude_dir = tmp_path.parent / ".claude" / "commands" / COMMANDS_SUBDIR
        claude_dir.mkdir(parents=True)

        result = should_update_commands(tmp_path)
        assert result is True


@pytest.mark.self_bootstrap
class TestDerivedCopySyncInvariant:
    """Self-bootstrap drift invariant: every distributed command's derived
    Claude copy must stay byte-identical to its template body.

    The .claude/commands/codexspec/ directory is an install artifact
    regenerated from templates/commands/; any hand-edit there never reaches
    users and is silently overwritten on reinstall (see the project
    constitution's Slash Command Template Modification Rules).
    """

    @staticmethod
    def _body(path: Path) -> str:
        text = path.read_text(encoding="utf-8")
        if text.startswith("---"):
            _, separator, remainder = text.partition("\n---\n")
            if separator and not remainder.startswith("---"):
                return remainder
        return text

    def test_claude_copies_match_template_bodies(self) -> None:
        repo_root = Path(__file__).parent.parent.parent
        templates_dir = repo_root / "templates" / "commands"
        derived_dir = repo_root / ".claude" / "commands" / "codexspec"
        drifted: dict[str, str] = {}
        for command in get_commands_metadata():
            template = templates_dir / command["file_name"]
            derived = derived_dir / command["file_name"]
            assert derived.exists(), f"Missing derived copy for {command['name']}: {derived}"
            if self._body(template) != self._body(derived):
                drifted[command["name"]] = command["file_name"]
        assert not drifted, (
            "Derived .claude copies drifted from templates; regenerate via codexspec init "
            f"instead of hand-editing: {drifted}"
        )

    def test_codex_skill_copies_exist_for_every_command(self) -> None:
        repo_root = Path(__file__).parent.parent.parent
        skills_dir = repo_root / ".agents" / "skills"
        missing = [
            command["name"]
            for command in get_commands_metadata()
            if not (skills_dir / f"codexspec-{command['name']}" / "SKILL.md").exists()
        ]
        assert not missing, f"Missing Codex skill copies for: {missing}"
