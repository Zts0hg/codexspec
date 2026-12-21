"""Build release samples independently of the repository's installed copies."""

import shutil
from pathlib import Path

from codexspec.integrations.claude import ClaudeIntegration
from internal.ci_policy import COMPATIBILITY_CLAUDE_COMMANDS, INTERNAL_CLAUDE_COMMANDS


def install_release_plugin(source: Path, repo: Path) -> None:
    """Generate public commands, hooks and helpers, then add the plugin-only entries."""
    claude = ClaudeIntegration()
    claude.install(repo.resolve(), repo / "templates/commands", force=True)
    for name in COMPATIBILITY_CLAUDE_COMMANDS | INTERNAL_CLAUDE_COMMANDS:
        shutil.copyfile(claude.commands_dir(source) / name, claude.commands_dir(repo) / name)
