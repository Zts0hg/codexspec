"""Command installer module for CodexSpec.

This module provides functions for installing, detecting, and migrating
CodexSpec slash commands.
"""

import os
import re
import shutil
import stat
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple, Optional, TypedDict

import yaml

from codexspec.installations.metadata import CLAUDE_CLEANUP_COMMAND, CLAUDE_CLEANUP_HELPER, CLEANUP_TEMPLATE
from codexspec.translator import (
    extract_frontmatter_fields,
    load_translation_cache,
    translate_template_frontmatter,
)

if TYPE_CHECKING:
    from codexspec.installations.upgrade import CleanupInstall

# Constants
COMMANDS_SUBDIR = "codexspec"  # Subdirectory name for commands
OLD_COMMAND_PREFIX = "codexspec."  # Prefix for old structure command files


class CommandMetadata(TypedDict):
    """Command metadata structure.

    Attributes:
        name: Command name without prefix (e.g., "constitution")
        display_name: Full display name (e.g., "/codexspec:constitution")
        description: Command description for list-commands output
        category: Command category ("core", "enhanced", "git", "review", or "utility")
        file_name: Template file name (e.g., "constitution.md")
    """

    name: str
    display_name: str
    description: str
    category: str
    file_name: str


def get_commands_metadata() -> list[CommandMetadata]:
    """Get metadata for all available CodexSpec commands.

    Returns a list of command metadata sorted by category, used for:
    - list-commands CLI command output formatting
    - init command installed commands summary display

    Returns:
        List of CommandMetadata dictionaries sorted by category priority:
        core (13) -> enhanced (9) -> git (4) -> review (1) -> utility (1)
        Total: 28 commands
    """
    return [
        # Core Commands (13)
        {
            "name": "constitution",
            "display_name": "/codexspec:constitution",
            "description": "制定或更新项目开发原则，写入 constitution.md 并检查相关文档的一致性。",
            "category": "core",
            "file_name": "constitution.md",
        },
        {
            "name": "specify",
            "display_name": "/codexspec:specify",
            "description": "澄清功能目标、范围和约束，将确认的需求整理为 requirements.md。",
            "category": "core",
            "file_name": "specify.md",
        },
        {
            "name": "blueprint",
            "display_name": "/codexspec:blueprint",
            "description": "规划多个功能，将确认的需求写入共享蓝图，并管理供 auto-dev 执行的待开发内容和顺序。",
            "category": "core",
            "file_name": "blueprint.md",
        },
        {
            "name": "generate-spec",
            "display_name": "/codexspec:generate-spec",
            "description": "将已确认需求编写为 spec.md，明确功能行为、异常处理和验收标准。",
            "category": "core",
            "file_name": "generate-spec.md",
        },
        {
            "name": "spec-to-design",
            "display_name": "/codexspec:spec-to-design",
            "description": "根据 spec.md 编写 design.md，定义组件、接口及关键技术决策。",
            "category": "core",
            "file_name": "spec-to-design.md",
        },
        {
            "name": "design-to-plan",
            "display_name": "/codexspec:design-to-plan",
            "description": "将 design.md 转化为 plan.md，安排实现阶段、执行顺序和验证步骤。",
            "category": "core",
            "file_name": "design-to-plan.md",
        },
        {
            "name": "plan-to-tasks",
            "display_name": "/codexspec:plan-to-tasks",
            "description": "将 plan.md 拆分为 tasks.md，明确具体工作、依赖和验证方法，并列出可测试任务的测试场景。",
            "category": "core",
            "file_name": "plan-to-tasks.md",
        },
        {
            "name": "review-spec",
            "display_name": "/codexspec:review-spec",
            "description": "审查 spec.md 的需求覆盖和验收标准，判断是否可进入设计阶段。",
            "category": "core",
            "file_name": "review-spec.md",
        },
        {
            "name": "review-design",
            "display_name": "/codexspec:review-design",
            "description": "审查 design.md 的需求覆盖与技术可行性，判断是否可制定实现计划。",
            "category": "core",
            "file_name": "review-design.md",
        },
        {
            "name": "review-plan",
            "display_name": "/codexspec:review-plan",
            "description": "审查 plan.md 的实现步骤、顺序和需求覆盖，判断是否可拆分任务。",
            "category": "core",
            "file_name": "review-plan.md",
        },
        {
            "name": "review-tasks",
            "display_name": "/codexspec:review-tasks",
            "description": "审查 tasks.md 的任务覆盖、依赖和验证方法，判断是否可开始实现。",
            "category": "core",
            "file_name": "review-tasks.md",
        },
        {
            "name": "implement-tasks",
            "description": "按 tasks.md 实现功能，执行测试与独立审查，并修复经核实的问题。",
            "display_name": "/codexspec:implement-tasks",
            "category": "core",
            "file_name": "implement-tasks.md",
        },
        {
            "name": "auto-dev",
            "display_name": "/codexspec:auto-dev",
            "description": "按蓝图顺序自动开发已确认需求，完成从规格到实现、验证和提交的流程。",
            "category": "core",
            "file_name": "auto-dev.md",
        },
        # Enhanced Commands (9)
        {
            "name": "clarify",
            "display_name": "/codexspec:clarify",
            "description": "通过问答澄清遗漏、歧义和矛盾，将确认结果同步到 requirements.md 和 spec.md。",
            "category": "enhanced",
            "file_name": "clarify.md",
        },
        {
            "name": "analyze",
            "display_name": "/codexspec:analyze",
            "description": "核对需求到任务的文档一致性，自动修复可由已确认需求确定的下游问题。",
            "category": "enhanced",
            "file_name": "analyze.md",
        },
        {
            "name": "checklist",
            "display_name": "/codexspec:checklist",
            "description": "生成需求质量检查清单，检查完整性、清晰度与场景覆盖，而非测试代码。",
            "category": "enhanced",
            "file_name": "checklist.md",
        },
        {
            "name": "tasks-to-issues",
            "display_name": "/codexspec:tasks-to-issues",
            "description": "将 tasks.md 中的任务创建为 GitHub Issue，附上相关文件、依赖及已有验收标准。",
            "category": "enhanced",
            "file_name": "tasks-to-issues.md",
        },
        {
            "name": "distill",
            "display_name": "/codexspec:distill",
            "description": "从工作交互中提取可复用经验，存入项目知识库，或审阅、修订和合并已有记录。",
            "category": "enhanced",
            "file_name": "distill.md",
        },
        {
            "name": "evolve",
            "display_name": "/codexspec:evolve",
            "description": "将已验证并认可的通用项目知识整理成命令或技能，经你确认后向上游提交 PR。",
            "category": "enhanced",
            "file_name": "evolve.md",
        },
        {
            "name": "onboard",
            "display_name": "/codexspec:onboard",
            "description": "扫描已有代码，将项目约定和明确限制记录到知识库，限制类记录经你审阅后保存。",
            "category": "enhanced",
            "file_name": "onboard.md",
        },
        {
            "name": "reverse-spec",
            "display_name": "/codexspec:reverse-spec",
            "description": "从已有代码生成架构概览或模块规格与设计；已有确认基线时报告差异。",
            "category": "enhanced",
            "file_name": "reverse-spec.md",
        },
        {
            "name": "debug",
            "display_name": "/codexspec:debug",
            "description": "复现报错或异常现象，定位根本原因，再进行最小修复并验证结果。",
            "category": "enhanced",
            "file_name": "debug.md",
        },
        # Git Workflow Commands (4)
        {
            "name": "commit-staged",
            "display_name": "/codexspec:commit-staged",
            "description": "仅根据暂存改动生成提交信息并执行已授权的提交；-p 只预览，不执行提交。",
            "category": "git",
            "file_name": "commit-staged.md",
        },
        {
            "name": "pr",
            "display_name": "/codexspec:pr",
            "description": "根据分支差异生成 GitHub PR 或 GitLab MR 的标题、说明与验证指引。",
            "category": "git",
            "file_name": "pr.md",
        },
        {
            "name": "release-notes",
            "display_name": "/codexspec:release-notes",
            "description": "根据 Git 历史增补 CHANGELOG.md 并生成发布说明，不执行发布。",
            "category": "git",
            "file_name": "release-notes.md",
        },
        {
            "name": "cleanup",
            "display_name": "/codexspec:cleanup",
            "description": "特性交付后，检查本地评审缓存、工作树和分支，只清理你批准的内容。",
            "category": "git",
            "file_name": CLEANUP_TEMPLATE,
        },
        # Code Review Commands (1)
        {
            "name": "review-code",
            "display_name": "/codexspec:review-code",
            "description": "审查 Git 改动并判断是否可合并；--audit 用于评估现有代码质量。",
            "category": "review",
            "file_name": "review-code.md",
        },
        # Utility Commands (1)
        {
            "name": "config",
            "display_name": "/codexspec:config",
            "description": "交互式设置语言、自动化和 worktree 等项目选项；--view 只查看配置。",
            "category": "utility",
            "file_name": "config.md",
        },
    ]


def _open_description(name: str, flags: int) -> int:
    # A late substitution must not turn optional metadata into a pipe wait.
    return os.open(name, flags | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0))


def _installed_description(directory: Path, name: str) -> str | None:
    """An older installation may already have unrelated content at a new command path."""
    try:
        info = _command_output(directory, name)
        if info is None:
            return None
        with open(directory / name, encoding="utf-8", opener=_open_description) as stream:
            actual = os.fstat(stream.fileno())
            if not stat.S_ISREG(actual.st_mode) or actual.st_nlink != 1:
                return None
            if os.name != "nt" and not os.path.samestat(actual, info):
                return None
            return extract_frontmatter_fields(stream.read())["description"]
    except (OSError, ValueError):
        return None


def get_installed_commands_metadata() -> list[CommandMetadata]:
    """Prefer each readable local translation and fall back independently to the built-in description."""
    commands_dir = Path.cwd() / ".claude" / "commands" / COMMANDS_SUBDIR
    metadata = get_commands_metadata()
    for cmd in metadata:
        if description := _installed_description(commands_dir, cmd["file_name"]):
            cmd["description"] = description
    return metadata


def _legacy_command(path: Path) -> bool:
    # Cleanup was introduced after the move to a subdirectory. An older
    # command with this destination is a project extension, even under --force.
    return (
        path.name.startswith(OLD_COMMAND_PREFIX)
        and path.suffix == ".md"
        and path.name.replace(OLD_COMMAND_PREFIX, "").casefold() != CLEANUP_TEMPLATE
    )


def detect_old_structure(claude_dir: Path) -> list[Path]:
    """Detect old structure command files that need migration.

    Looks for files with the OLD_COMMAND_PREFIX in the .claude/commands/
    root directory (not in subdirectories).

    Args:
        claude_dir: Path to the .claude directory

    Returns:
        List of Path objects for old structure command files
    """
    commands_dir = claude_dir / "commands"
    if not commands_dir.exists():
        return []

    old_files = []
    for file_path in commands_dir.iterdir():
        # Only check files in root commands directory, not subdirectories
        if _legacy_command(file_path) and file_path.is_file():
            old_files.append(file_path)

    return sorted(old_files)


def migrate_old_commands(
    claude_dir: Path,
    old_files: list[Path],
) -> bool:
    """Migrate old structure commands to new subdirectory.

    Pure file operation without user interaction. Moves old command files
    from .claude/commands/ to .claude/commands/codexspec/.

    Args:
        claude_dir: Path to the .claude directory
        old_files: List of old command file paths to migrate

    Returns:
        True if migration succeeded, False if any error occurred

    Note:
        This function performs pure file operations. User confirmation
        and output prompts should be handled in the CLI layer.
    """
    if not old_files:
        return True

    commands_dir = claude_dir / "commands"
    target_dir = commands_dir / COMMANDS_SUBDIR
    if any(path.parent != commands_dir or not _legacy_command(path) for path in old_files):
        return False

    try:
        # Ensure target directory exists
        target_dir.mkdir(parents=True, exist_ok=True)

        for old_file in old_files:
            # Remove prefix to get new filename
            # e.g., "codexspec.constitution.md" -> "constitution.md"
            new_name = old_file.name.replace(OLD_COMMAND_PREFIX, "")
            target_path = target_dir / new_name

            # Move file (shutil.move handles cross-filesystem moves)
            shutil.move(str(old_file), str(target_path))

        return True
    except Exception:
        return False


def _command_directory(path: Path) -> Path:
    """Use the managed spelling only when both names identify the same directory."""
    from codexspec.cleanup_runtime import installation_directory

    directory = installation_directory(path)
    expected = Path(CLAUDE_CLEANUP_COMMAND).parent
    parts = directory.parts[-3:]
    if parts != expected.parts and tuple(part.casefold() for part in parts) == expected.parts:
        standard = directory.parents[2] / expected
        if directory.is_dir() and standard.is_dir() and directory.samefile(standard):
            return installation_directory(standard)
    return directory


def _command_output(directory: Path, name: str) -> os.stat_result | None:
    """Validate the actual command or companion path, including custom bundles."""
    from codexspec.cleanup_runtime import check_output_mounts, checked

    path = directory / name
    info = checked(path, file=True, missing=True)
    standard = directory.parts[-3:] == Path(CLAUDE_CLEANUP_COMMAND).parent.parts
    check_output_mounts(directory.parents[2] if standard else directory.parent, path)
    return info


def install_commands_to_subdir(
    target_dir: Path,
    templates_dir: Path,
    force: bool = False,
    language: str = "en",
    translations_dir: Optional[Path] = None,
    *,
    cleanup: "CleanupInstall | None" = None,
) -> int:
    """Install command templates to subdirectory with optional translation.

    Pure file operation without user interaction. Copies template files
    from the templates directory to the target subdirectory, applying
    frontmatter translation if a non-English language is specified.

    Args:
        target_dir: Target directory (.claude/commands/codexspec)
        templates_dir: Source templates directory
        force: If True, overwrite existing files; if False, skip existing
        language: Target language for frontmatter translation (default: "en")
        translations_dir: Custom translations directory (for testing)
        cleanup: Earlier inspection retained by project initialization.

    Returns:
        Number of commands installed

    Note:
        This function performs pure file operations. User confirmation
        and output prompts should be handled in the CLI layer.
    """
    if not templates_dir.exists():
        return 0

    from codexspec.installations.retirement import retire_claude_entry

    target_dir = _command_directory(target_dir)
    templates = list(templates_dir.glob("*.md"))
    outputs = {template.name for template in templates}
    include_cleanup = CLEANUP_TEMPLATE in outputs
    include_commit = "commit-staged.md" in outputs
    if include_commit:
        outputs.update(("commit-staged-helper.py", "hooks/hooks.json"))
    if include_cleanup:
        outputs.add(Path(CLAUDE_CLEANUP_HELPER).name)
    # A dangling sibling link can become writable once its target is created.
    for name in sorted(outputs):
        _command_output(target_dir, name)

    translation_cache = load_translation_cache(language, translations_dir) if language != "en" else None

    def render(template: Path) -> str:
        content = template.read_text(encoding="utf-8")
        return translate_template_frontmatter(content, template.stem, language, translation_cache)

    if include_cleanup:
        from codexspec.cleanup_runtime import check_helper_destination
        from codexspec.installations.upgrade import CleanupInstall

        if cleanup is None:
            standard = target_dir.parts[-3:] == Path(CLAUDE_CLEANUP_COMMAND).parent.parts
            names = (CLAUDE_CLEANUP_COMMAND, CLAUDE_CLEANUP_HELPER)
            cleanup = CleanupInstall.direct(
                target_dir.parents[2] if standard else target_dir,
                names if standard else tuple(Path(name).name for name in names),
                force=force,
                custom=not standard,
                render=lambda: render(templates_dir / CLEANUP_TEMPLATE),
            )
            cleanup.check()
        else:
            cleanup.unchanged()
        check_helper_destination(target_dir, overwrite=force)

    retire_claude_entry(target_dir, templates_dir)

    # Ensure target directory exists
    target_dir.mkdir(parents=True, exist_ok=True)

    if include_cleanup and cleanup is not None:
        cleanup.install_helper(target_dir / Path(CLAUDE_CLEANUP_HELPER).name)

    if include_commit:
        from codexspec.commit_guidance import install_plugin_commit_guidance
        from codexspec.commit_runtime import install_helper

        _command_output(target_dir, "commit-staged-helper.py")
        install_helper(target_dir)
        _command_output(target_dir, "hooks/hooks.json")
        install_plugin_commit_guidance(target_dir)

    installed_count = 0
    for template_file in templates:
        target_path = target_dir / template_file.name

        # Skip if exists and not forcing
        if target_path.exists() and not force:
            continue

        content = render(template_file)

        _command_output(target_dir, template_file.name)
        if template_file.name == CLEANUP_TEMPLATE and cleanup is not None:
            cleanup.write_command(target_path, content)
        else:
            target_path.write_text(content, encoding="utf-8")
        installed_count += 1

    if cleanup is not None:
        cleanup.unchanged()
    return installed_count


def _owns_cleanup_command(path: Path) -> bool:
    """Earlier installations can have a project-defined command at this path."""
    from codexspec.installations.metadata import checked_path, read_metadata

    name = CLAUDE_CLEANUP_COMMAND
    path = path.absolute()
    if path.parts[-4:] != Path(name).parts:
        return False
    project = path.parents[3]
    try:
        inventory = read_metadata(project)
        return bool(inventory and name in inventory["files"] and checked_path(project, name, writing=True) == path)
    except (OSError, ValueError):
        return False


class _TranslationInput(NamedTuple):
    text: str
    mode: int
    device: int
    inode: int


class _TranslationChangedError(Exception):
    """A concurrent edit invalidated this translation alone."""


def _translation_input(path: Path) -> _TranslationInput | None:
    """Skip redirected or unowned inputs without blocking independent translations."""
    try:
        info = _command_output(path.parent, path.name)
        if not info or (path.name == CLEANUP_TEMPLATE and not _owns_cleanup_command(path)):
            return None
        return _TranslationInput(
            path.read_bytes().decode("utf-8"), stat.S_IMODE(info.st_mode), info.st_dev, info.st_ino
        )
    except (OSError, ValueError):
        return None


def _check_translation(path: Path, expected: _TranslationInput) -> None:
    if _translation_input(path) != expected:
        raise _TranslationChangedError


def _translation_spans(content: str) -> dict[str, tuple[int, int, int]]:
    """Find top-level scalars without reserializing user-authored YAML or Markdown."""
    header = re.match(r"---\r?\n(.*?)^---(?:\r?\n|\Z)", content, re.DOTALL | re.MULTILINE)
    if not header:
        return {}
    try:
        node = yaml.compose(header[1], Loader=yaml.BaseLoader)
    except (yaml.YAMLError, RecursionError):
        return {}
    if not isinstance(node, yaml.MappingNode) or node.flow_style:
        return {}

    spans = {}
    for key, value in node.value:
        if not isinstance(key, yaml.ScalarNode) or key.value not in ("description", "argument-hint"):
            continue
        if not isinstance(value, yaml.ScalarNode) or value.start_mark.index < key.end_mark.index:
            # An alias points back to its definition, possibly in an unrelated field.
            continue
        start = header.start(1) + value.start_mark.index
        end = header.start(1) + value.end_mark.index
        # For "? description" without a colon, PyYAML locates the implicit
        # null at the *next* token. Only replace an empty value immediately
        # after its own value indicator. Leave key-only syntax untouched.
        if start == end and content[start - 1] != ":":
            continue
        if content[start:end].startswith(("&", "!")):
            continue
        # YAML includes the following line break in a block scalar's span.
        while end > start and content[end - 1] in "\r\n":
            end -= 1
        spans[key.value] = (start, end, key.start_mark.column)
    return spans


def _refresh_command_fields(content: str, rendered: str) -> str:
    source = _translation_spans(rendered)
    current = _translation_spans(content)
    newline = "\r\n" if content.startswith("---\r\n") else "\n"
    # Use the rendered scalar including YAML quoting. Work backwards so that
    # replacing a field does not move the offsets of fields still to update.
    for name, (start, end, indent) in sorted(current.items(), key=lambda item: item[1], reverse=True):
        if name not in source:
            continue
        left, right, _ = source[name]
        replacement = rendered[left:right]
        needs_space = start == end
        # The block header, including its comment, is inside the YAML span.
        # A single-line scalar's comment instead follows the span.
        block = re.match(r"[|>][1-9+-]*([ \t]*(?:#[^\r\n]*)?)(\r?\n|$)", content[start:end])
        suffix = block[1] if block else ""
        header_break = block[2] if block and block[2] else newline
        if replacement.startswith(("|", ">")):
            if not block:
                trailing = re.match(r"[ \t]*(?:#[^\r\n]*)?", content[end:])
                if trailing:
                    suffix = trailing[0]
                    end += len(suffix)
            header, _, body = replacement.partition("\n")
            lines = [" " * indent + line if line else "" for line in body.split("\n")]
            replacement = header + suffix + header_break + newline.join(lines)
        else:
            replacement = replacement.replace("\n", newline) + suffix
            if block and block[2] and (after := re.match(r"\r?\n", content[end:])):
                replacement += header_break
                end += len(after[0])
        if needs_space:
            replacement = " " + replacement
        content = content[:start] + replacement + content[end:]
    return content


def update_installed_command_frontmatter(
    target_dir: Path,
    templates_dir: Path,
    language: str = "en",
    translations_dir: Optional[Path] = None,
) -> int:
    """Update frontmatter translations for already-installed command files.

    This preserves command bodies and any non-translated frontmatter while
    refreshing the language-specific ``description`` and ``argument-hint`` fields.
    Missing installed commands are intentionally skipped.
    """
    from codexspec.installations.metadata import atomic_write

    try:
        target_dir = _command_directory(target_dir)
    except (OSError, ValueError):
        return 0
    if not target_dir.exists() or not templates_dir.exists():
        return 0

    translation_cache = None
    if language != "en":
        translation_cache = load_translation_cache(language, translations_dir)

    updated_count = 0
    for template_file in templates_dir.glob("*.md"):
        target_path = target_dir / template_file.name
        original = _translation_input(target_path)
        if original is None:
            continue

        template_content = template_file.read_text(encoding="utf-8")
        template_name = template_file.stem
        rendered_template = translate_template_frontmatter(template_content, template_name, language, translation_cache)
        updated_content = _refresh_command_fields(original.text, rendered_template)
        if updated_content == original.text or _translation_input(target_path) != original:
            continue
        try:
            atomic_write(
                target_path,
                updated_content.encode("utf-8"),
                original.mode,
                before_publish=partial(_check_translation, target_path, original),
            )
        except _TranslationChangedError:
            continue
        updated_count += 1

    return updated_count


def should_update_commands(codexspec_dir: Path) -> bool:
    """Check if commands need updating (subdirectory already exists).

    Args:
        codexspec_dir: Path to the .codexspec directory

    Returns:
        True if the commands subdirectory exists, indicating update mode
    """
    # Check if .claude/commands/codexspec exists
    claude_commands_subdir = codexspec_dir.parent / ".claude" / "commands" / COMMANDS_SUBDIR
    return claude_commands_subdir.exists()
