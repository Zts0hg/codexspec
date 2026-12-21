"""Check the shared instructions and their delivery. Reader judgments use the separate case collection."""

import hashlib
import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from codexspec import app

ROOT = Path(__file__).resolve().parents[1]
COMMANDS = ROOT / "templates" / "commands"
FRAGMENT = ROOT / "internal" / "command_templates" / "fragments" / "expression-standard.md"


def test_first_question_and_summary_instructions():
    """TS-02 through TS-06. Protect obligations that generic advice on clear writing omitted."""
    standard = " ".join(FRAGMENT.read_text(encoding="utf-8").split())
    for instruction in (
        "verify the facts and assumptions behind each option",
        "Treat examples as illustrations",
        "Keep required approvals",
        "Separate independent decisions",
        "why a choice is needed now",
        "terms the reader may not know",
        "what it does in this situation",
        "same concrete situation",
        "what stays the same",
        "Read only what the recipient will see",
        "rewrite before sending",
        "conditions, affected object, action, exceptions and consequences",
        "settled decisions, pending choices and assumptions",
    ):
        assert instruction in standard


@pytest.mark.parametrize("command", sorted(p.stem for p in COMMANDS.glob("*.md")))
def test_expression_standard_reaches_both_hosts(command):
    """TS-01, TS-07. Catch even a synchronized command that dropped the shared include."""
    standard = FRAGMENT.read_bytes().strip()
    template = COMMANDS / f"{command}.md"
    assert template.read_bytes().count(standard) == 1
    manifest = json.loads((ROOT / ".codexspec" / "installation.json").read_text(encoding="utf-8"))
    for path in (f".claude/commands/codexspec/{command}.md", f".agents/skills/codexspec-{command}/SKILL.md"):
        content = (ROOT / path).read_bytes()
        assert content.count(standard) == 1, path
        assert hashlib.sha256(content).hexdigest() == manifest["files"][path], path


def test_fresh_install_includes_instructions_without_case_material(tmp_path):
    """TS-08. Check both host formats in a new project with different language settings."""
    result = CliRunner().invoke(app, ["init", str(tmp_path), "--force", "--ai", "both", "--lang", "en", "--no-git"])
    assert result.exit_code == 0, result.output
    # Fresh installs use native newlines. The repository copies above remain byte-pinned.
    standard = FRAGMENT.read_text(encoding="utf-8").strip()
    for template in COMMANDS.glob("*.md"):
        for path in (
            tmp_path / ".claude/commands/codexspec" / template.name,
            tmp_path / ".agents/skills" / f"codexspec-{template.stem}" / "SKILL.md",
        ):
            assert path.read_text(encoding="utf-8").count(standard) == 1, path
    for filename in ("expression-cases.md", "expression-checks.md"):
        assert not list(tmp_path.rglob(filename))
