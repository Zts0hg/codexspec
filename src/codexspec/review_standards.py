"""Install the shared runtime review standards into a selected project."""

from pathlib import Path

from .automation import AutomationError
from .installations.metadata import checked_path


def _check_destination(project: Path, target: Path) -> None:
    try:
        checked_path(project, target.relative_to(project).as_posix(), writing=True)
    except ValueError as exc:
        raise AutomationError("unsafe_write_path", str(exc)) from exc


def install_review_standards(source: Path, project: Path, *, force: bool = False) -> int:
    """Copy distributed Markdown bytes, preserving existing edits unless updating.

    All destinations are checked before the first copy. Unrelated extension
    files remain project-owned; no source/development mechanism is interpreted.
    """
    if not source.is_dir():
        raise AutomationError("missing_review_standards", str(source))
    files = sorted(source.rglob("*.md"))
    if not files:
        raise AutomationError("missing_review_standards", str(source))
    destination = project / ".codexspec" / "review-code"
    copies = [(path, destination / path.relative_to(source)) for path in files]
    for _, target in copies:
        _check_destination(project, target)
    count = 0
    for path, target in copies:
        # A previous copy may have changed a later destination. Check again
        # before creating a parent, skipping a file or writing its bytes.
        _check_destination(project, target)
        if target.exists() and not force:
            continue
        data = path.read_bytes()
        target.parent.mkdir(parents=True, exist_ok=True)
        _check_destination(project, target)
        target.write_bytes(data)
        count += 1
    return count
