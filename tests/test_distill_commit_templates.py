"""Contract checks for automatic-only, non-blocking knowledge submission."""

from pathlib import Path

from codexspec.profile import render_profile_block

COMMANDS = Path(__file__).resolve().parents[1] / "templates/commands"


def text(name):
    return (COMMANDS / f"{name}.md").read_text(encoding="utf-8")


def test_manual_control_and_automatic_origin():
    """S016/S017: manual review stays manual; ambient capture declares its origin."""
    distill = text("distill")
    assert "CODEXSPEC_DISTILL_ORIGIN: automatic" in distill
    assert "Manual invocations MUST NOT automatically stage or commit" in " ".join(distill.split())
    assert "distill-start" in distill and "before the first profile write" in distill
    block = render_profile_block()
    assert "CODEXSPEC_DISTILL_ORIGIN: automatic" in block
    assert "separate local commit" in block
    for name in ("commit-staged", "implement-tasks", "pr"):
        section = text(name).split("## Automatic Distillation", 1)[1]
        assert "CODEXSPEC_DISTILL_ORIGIN: automatic" in section
        assert "CODEXSPEC_DISTILL_WORKSPACE" in section
        assert "auto_distill" in section


def test_bounded_recovery_is_scoped_and_nonblocking():
    """S018: only distill-content commit failures receive automatic recovery."""
    distill = text("distill")
    assert "at most three total submission attempts" in distill
    assert "failures while committing distill content" in distill
    assert "reprepare" in distill and "reanalyze" in distill
    assert "continue the main workflow" in distill
    assert "never changes the caller's result" in distill
    assert "pre-existing" in distill and "expected" in distill


def test_knowledge_submission_uses_preview_and_preserves_original_commit():
    """S019: knowledge message analysis cannot recursively trigger capture."""
    distill = text("distill")
    assert "/codexspec:commit-staged -p" in distill
    assert "distill-commit" in distill
    assert "must not trigger another distill" in distill
    commit = text("commit-staged")
    assert "never alters the commit or its message" in commit
    assert "separate local knowledge commit" in commit
    assert "Do not create a commit or invoke distill" in commit


def test_delegated_ownership_stays_with_auto_dev():
    """S020: the ordinary finalizer does not bypass the auto-dev owner."""
    distill = text("distill")
    assert "_auto-dev-helper prepare-feature" in distill
    assert "commit-feature" in distill and "token" in distill
    assert "Do not use distill-commit" in distill
    assert "required_scope" in distill
    assert 'distill: {"transaction"' in distill
    assert "native index" in distill


def test_no_publication_and_pr_description_unchanged():
    """S021: the additional Git operation is a local knowledge commit only."""
    assert "Never push" in text("distill")
    section = text("pr").split("## Automatic Distillation", 1)[1]
    assert "never alters the generated description" in section
    assert "No push" in section
