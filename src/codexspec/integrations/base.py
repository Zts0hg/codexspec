"""Shared integration protocol."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from codexspec.installations.upgrade import CleanupInstall


class Integration(Protocol):
    """Protocol implemented by each AI coding tool integration."""

    key: str
    display_name: str
    context_file: str

    def invocation_for(self, command_name: str) -> str:
        """Return the user-facing invocation for a CodexSpec command."""
        ...

    def install(
        self,
        target_dir: Path,
        templates_dir: Path,
        *,
        force: bool = False,
        language: str = "en",
        cleanup: CleanupInstall | None = None,
    ) -> int:
        """Install this integration into target_dir."""
        ...
