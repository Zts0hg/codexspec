"""Reconcile recorded installation ownership with the desired file inventory."""

from __future__ import annotations

import os
from pathlib import Path
from typing import TYPE_CHECKING, Collection, Iterable

from .metadata import METADATA, PREFIXES, checked_path, read_metadata

if TYPE_CHECKING:
    from .upgrade import Plan


def selected_path(name: str, integrations: Collection[str], *, commands_only: bool = False) -> bool:
    if name.startswith(".claude/commands/codexspec/"):
        return "claude" in integrations and (not commands_only or name.endswith(".md"))
    if name.startswith(".agents/skills/codexspec-") and name.endswith("/SKILL.md"):
        return "codex" in integrations
    if commands_only:
        return False
    if name == "CLAUDE.md":
        return "claude" in integrations
    if name == "AGENTS.md":
        return "codex" in integrations
    return name.startswith(PREFIXES) or name == ".codexspec/.gitignore"


def command_paths(templates: Path, integrations: Collection[str]) -> set[str]:
    files = set()
    for template in templates.glob("*.md"):
        if "claude" in integrations:
            files.add(f".claude/commands/codexspec/{template.name}")
        if "codex" in integrations:
            files.add(f".agents/skills/codexspec-{template.stem}/SKILL.md")
    return files


def installation_metadata(root: Path) -> dict | None:
    """Distinguish first installation from an existing tree with lost ownership data."""
    previous = read_metadata(root)
    if previous is not None:
        return previous
    patterns = (
        ".claude/commands/codexspec.*.md",
        ".claude/commands/codexspec/*.md",
        ".agents/skills/codexspec-*/SKILL.md",
        *(prefix + "**/*" for prefix in PREFIXES),
    )
    if any(os.path.lexists(path) and not path.is_dir() for pattern in patterns for path in root.glob(pattern)):
        raise ValueError(f"existing installation has no managed-file inventory: {METADATA}")
    return None


def prepare_retirement(
    root: Path,
    integrations: Iterable[str],
    target_files: Collection[str] | None = None,
    *,
    commands_only: bool = True,
    require_metadata: bool = True,
) -> Plan | None:
    """Prepare and validate recorded removals without modifying project files."""
    from .upgrade import Plan, preflight, state

    root = root.absolute()
    selected = set(integrations)
    metadata_state = state(root, METADATA)
    previous = installation_metadata(root) if require_metadata else read_metadata(root)
    if target_files is None:
        from codexspec import get_templates_dir

        target_files = command_paths(get_templates_dir() / "commands", selected)
    for name in target_files:
        checked_path(root, name, writing=True)
    if previous is None:
        return None
    originals = {}
    for name in sorted(set(previous["files"]) - set(target_files)):
        if not selected_path(name, selected, commands_only=commands_only):
            continue
        original = state(root, name)
        if original.data is not None:
            originals[name] = original
    if not originals:
        return None
    plan = Plan(root, "", {}, {name: None for name in originals}, originals, {METADATA: metadata_state})
    preflight(plan)
    return plan


def retire_entries(
    root: Path,
    integrations: Iterable[str],
    target_files: Collection[str] | None = None,
    *,
    require_metadata: bool = True,
) -> None:
    from .upgrade import apply_plan

    plan = prepare_retirement(root, integrations, target_files, require_metadata=require_metadata)
    if plan is not None:
        apply_plan(plan)


def retire_claude_entry(target: Path, templates: Path) -> None:
    """Reconcile standard installation destinations; custom copy targets have no ownership record."""
    if tuple(target.parts[-3:]) == (".claude", "commands", "codexspec"):
        retire_entries(target.parents[2], {"claude"}, command_paths(templates, {"claude"}), require_metadata=False)
