"""Codex CLI integration."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any

import yaml

from codexspec.commands.installer import get_commands_metadata
from codexspec.commit_guidance import inject_commit_guidance
from codexspec.installations.metadata import CLEANUP_TEMPLATE, CODEX_CLEANUP_SKILL, checked_path
from codexspec.profile import inject_profile_block
from codexspec.specs_context import inject_specs_context
from codexspec.translator import load_translation_cache, translate_template_frontmatter

if TYPE_CHECKING:
    from codexspec.installations.upgrade import CleanupInstall

CODEXSPEC_CONTEXT_START = "<!-- CODEXSPEC START -->"
CODEXSPEC_CONTEXT_END = "<!-- CODEXSPEC END -->"


class CodexIntegration:
    """Installs CodexSpec as Codex skills."""

    key = "codex"
    display_name = "Codex CLI"
    context_file = "AGENTS.md"

    def invocation_for(self, command_name: str) -> str:
        """Return the Codex skill mention invocation."""
        return f"$codexspec:{command_name}"

    def skills_dir(self, target_dir: Path) -> Path:
        """Return the Codex skills destination."""
        return target_dir / ".agents" / "skills"

    def install(
        self,
        target_dir: Path,
        templates_dir: Path,
        *,
        force: bool = False,
        language: str = "en",
        cleanup: CleanupInstall | None = None,
    ) -> int:
        """Install Codex skills and the Codex context file."""
        checked_path(target_dir, self.context_file, writing=True)
        count = self.install_skills(target_dir, templates_dir, force=force, language=language, cleanup=cleanup)
        self.ensure_context_file(target_dir)
        return count

    def install_skills(
        self,
        target_dir: Path,
        templates_dir: Path,
        *,
        force: bool = False,
        language: str = "en",
        cleanup: CleanupInstall | None = None,
    ) -> int:
        """Render command templates into Codex SKILL.md files."""
        if not templates_dir.exists():
            return 0

        from codexspec.cleanup_runtime import installation_directory
        from codexspec.installations.retirement import command_paths, retire_entries
        from codexspec.installations.upgrade import CleanupInstall

        target_dir = installation_directory(target_dir)
        descriptions = {cmd["file_name"]: cmd["description"] for cmd in get_commands_metadata()}
        translation_cache = load_translation_cache(language) if language != "en" else None

        def render(template: Path) -> str:
            content = template.read_text(encoding="utf-8")
            content = translate_template_frontmatter(content, template.stem, language, translation_cache)
            return self.render_skill(template.stem, content, descriptions.get(template.name, ""))

        if (templates_dir / CLEANUP_TEMPLATE).is_file():
            if cleanup is None:
                cleanup = CleanupInstall.direct(
                    target_dir,
                    (CODEX_CLEANUP_SKILL,),
                    force=force,
                    render=lambda: render(templates_dir / CLEANUP_TEMPLATE),
                )
                cleanup.check()
            else:
                cleanup.unchanged()
        retire_entries(target_dir, {"codex"}, command_paths(templates_dir, {"codex"}), require_metadata=False)
        if cleanup is not None:
            cleanup.unchanged()

        installed_count = 0
        for template_file in sorted(templates_dir.glob("*.md")):
            command_name = template_file.stem
            skill_dir = self.skills_dir(target_dir) / f"codexspec-{command_name}"
            skill_file = skill_dir / "SKILL.md"
            if skill_file.exists() and not force:
                continue

            skill_content = render(template_file)
            checked_path(target_dir, skill_file.relative_to(target_dir).as_posix(), writing=True)
            skill_dir.mkdir(parents=True, exist_ok=True)
            if template_file.name == CLEANUP_TEMPLATE and cleanup is not None:
                cleanup.write_command(skill_file, skill_content)
            else:
                skill_file.write_text(skill_content, encoding="utf-8")
            installed_count += 1

        if cleanup is not None:
            cleanup.unchanged()
        return installed_count

    def ensure_context_file(self, target_dir: Path) -> None:
        """Create or update AGENTS.md with a managed CodexSpec section."""

        def destination() -> Path:
            # Each injection writes the file independently. A preceding write
            # does not establish ownership of the next destination.
            return checked_path(target_dir, self.context_file, writing=True)

        context_path = destination()
        existing = context_path.read_text(encoding="utf-8") if context_path.exists() else ""
        section = self._context_section()

        pattern = re.compile(
            rf"{re.escape(CODEXSPEC_CONTEXT_START)}.*?{re.escape(CODEXSPEC_CONTEXT_END)}",
            re.DOTALL,
        )
        if pattern.search(existing):
            updated = pattern.sub(section.strip(), existing)
        elif existing.strip():
            updated = existing.rstrip() + "\n\n" + section
        else:
            updated = "# AGENTS.md\n\n" + section

        destination().write_text(updated, encoding="utf-8")

        # Inject the profile block (pointers only, no @import) alongside the
        # skills section, as its own bounded, idempotent managed block.
        inject_profile_block(destination())
        invocation = self.invocation_for("commit-staged")
        inject_commit_guidance(destination(), invocation)
        inject_specs_context(destination())

    def render_skill(self, command_name: str, content: str, fallback_description: str = "") -> str:
        """Render one command template into a Codex SKILL.md."""
        frontmatter, body = _split_frontmatter(content)
        description = str(frontmatter.get("description") or fallback_description or f"CodexSpec {command_name}")
        body = _render_script_placeholders(body, frontmatter)
        body = _render_codex_body(command_name, body)

        return f"---\nname: codexspec:{command_name}\ndescription: {_yaml_scalar(description)}\n---\n\n{body.strip()}\n"

    def _context_section(self) -> str:
        return f"""{CODEXSPEC_CONTEXT_START}
## CodexSpec

This project uses CodexSpec for requirements-first spec-driven development.

Use these Codex skills when working on CodexSpec workflows:

- `$codexspec:constitution` to create or update project principles.
- `$codexspec:specify` to capture confirmed requirements.
- `$codexspec:blueprint` to discuss and maintain confirmed requirements in the shared blueprint.
- `$codexspec:generate-spec` to produce `spec.md`.
- `$codexspec:spec-to-design` to produce `design.md`.
- `$codexspec:design-to-plan` to produce `plan.md`.
- `$codexspec:plan-to-tasks` to produce `tasks.md`.
- `$codexspec:implement-tasks` to implement approved tasks.
- `$codexspec:auto-dev` to develop pending blueprint requirements autonomously in document order.
- `$codexspec:distill` to capture reusable cross-feature knowledge into `.codexspec/profile/`.
- `$codexspec:evolve` to contribute vetted profile knowledge back upstream via a reviewed PR.

Before making workflow decisions, read `.codexspec/memory/constitution.md`.
{CODEXSPEC_CONTEXT_END}
"""


def _split_frontmatter(content: str) -> tuple[dict[str, Any], str]:
    if not content.startswith("---"):
        return {}, content
    parts = content.split("---", 2)
    if len(parts) < 3:
        return {}, content
    try:
        parsed = yaml.safe_load(parts[1]) or {}
    except yaml.YAMLError:
        parsed = {}
    if not isinstance(parsed, dict):
        parsed = {}
    return parsed, parts[2]


def _render_script_placeholders(body: str, frontmatter: dict[str, Any]) -> str:
    scripts = frontmatter.get("scripts")
    if not isinstance(scripts, dict):
        return body
    preferred = "ps" if sys.platform == "win32" else "sh"
    default_command = str(scripts.get(preferred) or scripts.get("sh") or scripts.get("ps") or "")
    sh_command = str(scripts.get("sh") or default_command)
    ps_command = str(scripts.get("ps") or default_command)

    lines: list[str] = []
    for line in body.splitlines(keepends=True):
        if "{SCRIPT}" not in line:
            lines.append(line)
        elif "PowerShell:" in line:
            lines.append(line.replace("{SCRIPT}", ps_command))
        elif "Bash:" in line:
            lines.append(line.replace("{SCRIPT}", sh_command))
        else:
            lines.append(line.replace("{SCRIPT}", default_command))
    return "".join(lines)


def _render_codex_body(command_name: str, body: str) -> str:
    arg_text = f"the text after the $codexspec:{command_name} skill mention"
    body = body.replace("$ARGUMENTS", arg_text)
    body = body.replace("{ARGS}", arg_text)
    return re.sub(r"/codexspec:([A-Za-z0-9-]+)", r"$codexspec:\1", body)


def _yaml_scalar(value: str) -> str:
    if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 _.,:/()'\"-]*", value):
        return value
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'
