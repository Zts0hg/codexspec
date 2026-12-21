"""Installed instruction contracts for persistent implementation records.

These tests verify shipped obligations and actual installation, not live-model
compliance. Semantic scenario walkthroughs supplement them in feature evidence.
"""

import re
from pathlib import Path

import pytest
from typer.testing import CliRunner

from codexspec import app

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "templates/docs"
SOURCES = ROOT / "internal/command_templates/sources"


def normalized(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").replace("**", "").replace("`", "").split())


@pytest.fixture(params=["source", "template", "claude", "codex"])
def implement(request, command_installation):
    paths = {
        "source": SOURCES / "implement-tasks.md",
        "template": ROOT / "templates/commands/implement-tasks.md",
        "claude": command_installation / ".claude/commands/codexspec/implement-tasks.md",
        "codex": command_installation / ".agents/skills/codexspec-implement-tasks/SKILL.md",
    }
    return normalized(paths[request.param])


def test_capture_preserves_progress_without_treating_notes_as_finished(implement):
    capture = implement.split("## Continuous Feature Records", 1)[1].split("## Instructions", 1)[0]
    assert "Quick notes are fine during execution" in capture
    assert "resume unfinished work" in capture
    assert "without renumbering or duplicating" in capture
    assert "significant failed repairs" in capture
    assert "remaining work and recovery context" in capture
    assert "problem summary, action and outcome readable" in capture


def test_archive_separates_the_formal_report_from_machine_and_component_output(implement):
    capture = implement.split("## Continuous Feature Records", 1)[1].split("## Instructions", 1)[0]
    assert capture.index("Validate the current invocation") < capture.index(
        "Preserve the six-section human report once"
    )
    assert "even when embedded in a single message" in capture
    assert "Keep full JSON in the external review store" in capture
    assert "unique facts" in capture and "source identity" in capture
    assert "Do not append duplicate component reports" in capture
    assert "without a cache" in capture
    assert "retain the exact validated JSON" not in implement
    assert "malformed attempts" in capture
    assert "reconcile older inline payloads" in capture
    assert "protect the original, disclose the gap" in capture
    assert "use a fresh complete review, and disclose the gap" in implement


def test_delivery_requires_whole_document_editing_then_recheck(implement):
    gate = implement.split("#### 7.7 Record Delivery Check", 1)[1].split("### 8.", 1)[0]
    assert gate.index("Read both records in full") < gate.index("Edit the pair") < gate.index("Recheck the edited")
    assert "including earlier rounds" in gate
    assert "Keep stable anchors" in gate
    assert "A running log fails even when every link works" in gate
    assert "under unresolved matters" in gate
    assert "Keep a failed repair that explains a regression" in gate
    assert "no routine narration, duplicate reports, copied machine payloads" in gate
    assert "correct the records and repeat" in gate
    assert "delivery is incomplete" in gate
    assert "code-review PASS remains" in gate


def test_record_quality_preserves_needed_detail_and_the_original_gate(implement):
    gate = implement.split("#### 7.7 Record Delivery Check", 1)[1].split("### 8.", 1)[0]
    assert "no length limit" in gate
    assert "missing unique evidence" in gate
    assert "earlier conclusions have not been rewritten" in gate
    assert "A successful envelope additionally requires" in implement
    assert "malformed companion cannot authorize" in implement
    assert "same non-record projection" in gate


def test_document_prompts_guide_placement_and_final_review():
    implementation = normalized(DOCS / "implementation-template.md")
    review = normalized(DOCS / "review-code-template.md")
    assert "under the appropriate heading" in implementation
    assert "read both records in full" in implementation
    assert "read both records in full" in review
    assert "six-section" in review and "once" in review
    assert "unique facts" in review and "source identity" in review
    assert "Keep full JSON in the external review store" in review
    assert "in fenced JSON blocks" not in review


def test_s02_resume_preserves_feature_history(implement):
    for obligation in [
        "Continuous Feature Records",
        "implementation.md",
        "review-code.md",
        "Do not group history by command invocation",
        "Do not repeat completed implementation solely",
        "highest existing round",
        "before appending",
        "pre-adoption",
    ]:
        assert obligation in implement


def test_s03_links_do_not_assume_round_local_ids_are_global(implement):
    for obligation in [
        "round plus original finding ID",
        "not one-to-one",
        "relative Markdown links",
        "later re-review",
        "independently verify",
    ]:
        assert obligation in implement


def test_s04_actual_treatment_and_failed_attempts_remain_visible(implement):
    for obligation in [
        "significant failed repairs",
        "refutation evidence",
        "maintenance dispositions",
        "unavailable",
        "Never invent",
        "actual verification",
    ]:
        assert obligation in implement


def test_s05_s09_delivery_is_separate_from_code_verdict(implement):
    for obligation in [
        "Record Delivery Check",
        "delivery_status: complete | incomplete",
        "code-review PASS",
        "broken links",
        "source-result fidelity",
        "unreadable",
        "do not overwrite",
    ]:
        assert obligation in implement


def test_s06_s07_isolation_is_narrow_and_covers_indirect_inputs():
    protocol = normalized(ROOT / "templates/review-code/change-review.md")
    for obligation in [
        "Process Record Boundary",
        "resolved feature directory",
        "implementation.md",
        "review-code.md",
        "not a basename",
        "symlink",
        "hard link",
        "renamed",
        "primary and specialist",
        "search",
        "diff",
        "mirror",
        "INCONCLUSIVE",
        "non-narrative",
    ]:
        assert obligation in protocol
    coordinator = normalized(SOURCES / "review-code.md")
    assert "Process Record Boundary" in coordinator


def test_s08_result_only_publication_does_not_mask_other_changes(implement):
    protocol = normalized(ROOT / "templates/review-code/change-review.md")
    for obligation in [
        "codexspec-process-records-v1",
        "non-record projection",
        "derived counts",
        "full inventory",
        "old cache",
    ]:
        assert obligation in protocol
    for obligation in [
        "after publication",
        "same non-record projection",
        "Any other change",
        "re-review",
    ]:
        assert obligation in implement


def test_s10_auto_dev_requires_record_delivery():
    content = normalized(SOURCES / "auto-dev.md")
    assert "delivery_status: complete" in content
    assert "code-review PASS alone" in content
    assert "implementation.md" in content
    assert "review-code.md" in content


def test_s01_s03_template_links_and_initial_state():
    implementation = (DOCS / "implementation-template.md").read_text(encoding="utf-8")
    review = (DOCS / "review-code-template.md").read_text(encoding="utf-8")
    assert "incomplete" in implementation
    assert "not performed" in review
    assert "PASS | FAIL | INCONCLUSIVE" in review
    templates = {"implementation.md": implementation, "review-code.md": review}
    for text in templates.values():
        for filename, anchor in re.findall(r"\]\((implementation\.md|review-code\.md)#([a-z0-9-]+)\)", text):
            assert f'id="{anchor}"' in templates[filename]


@pytest.mark.parametrize("ai", ["claude", "codex", "both"])
@pytest.mark.parametrize("document_newline", [None, "\r\n"], ids=["native-newline", "windows-newline"])
def test_s01_s11_init_installs_both_record_templates(tmp_path, ai, document_newline, monkeypatch):
    project = tmp_path / "record-project"
    installed_docs = project / ".codexspec/templates/docs"
    original_write_text = Path.write_text

    def write_document(path, data, *args, **kwargs):
        if path.parent == installed_docs and kwargs.get("newline") is None:
            kwargs["newline"] = document_newline
        return original_write_text(path, data, *args, **kwargs)

    # Model the docs installer's native Windows conversion on every test platform.
    with monkeypatch.context() as patcher:
        if document_newline is not None:
            patcher.setattr(Path, "write_text", write_document)
        result = CliRunner().invoke(app, ["init", str(project), "--ai", ai, "--lang", "en", "--no-git"])
    assert result.exit_code == 0, result.stdout
    for filename in ("implementation-template.md", "review-code-template.md"):
        if document_newline is not None:
            assert b"\r\n" in (installed_docs / filename).read_bytes()
        # Documentation text is identical despite native newline representation.
        assert (installed_docs / filename).read_text(encoding="utf-8") == (DOCS / filename).read_text(encoding="utf-8")
    for host in ["claude", "codex"] if ai == "both" else [ai]:
        entry = (
            project / ".claude/commands/codexspec/implement-tasks.md"
            if host == "claude"
            else project / ".agents/skills/codexspec-implement-tasks/SKILL.md"
        )
        content = normalized(entry)
        assert "Continuous Feature Records" in content
        assert "Record Delivery Check" in content
        assert "Read both records in full" in content
        assert "Keep full JSON in the external review store" in content


def test_formal_report_is_portable_at_the_source():
    protocol = normalized(ROOT / "templates/review-code/change-review.md")
    output = protocol.split("## Defect-Gate Output Contract", 1)[1].split("<review-code-result>", 1)[0]
    assert "records path" not in output
    assert "standalone and workflow" in output
    assert "every section" in output and "review-cache paths or links" in output
    assert "logical location" in output and "remaining obligations" in output
    assert "temporary index" in protocol and "remove it" in protocol
    audit = normalized(ROOT / "templates/review-code/quality-assessment.md")
    assert "review-cache paths or links" in audit
    assert "Reviewed version" in audit and "limitations" in audit


def test_active_history_survives_handover_without_external_storage(implement):
    capture = implement.split("## Continuous Feature Records", 1)[1].split("## Instructions", 1)[0]
    gate = implement.split("#### 7.7 Record Delivery Check", 1)[1].split("### 8.", 1)[0]
    assert "commit, pull request, pause or new conversation" in capture
    assert "exploratory review" in capture
    assert "remove only the locator" in capture
    assert "external review storage unavailable" in gate
    assert "missing final result" in gate and "even one cache reference" in gate
    assert "all documents in the active feature" in gate
    for name in ("implementation-template.md", "review-code-template.md"):
        assert "review-cache paths or links" in normalized(DOCS / name)
