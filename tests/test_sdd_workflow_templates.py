"""Contract tests for the requirements-first SDD workflow."""

import json
from pathlib import Path

import pytest

from codexspec.translator import extract_frontmatter_fields

ROOT = Path(__file__).parent.parent
COMMANDS = ROOT / "templates" / "commands"
DOCS = ROOT / "templates" / "docs"
TRANSLATIONS = ROOT / "templates" / "translations"
SUPPORTED_LANGS = ["en", "zh-CN", "ja", "ko", "de", "es", "fr", "pt-BR"]


def read_command(name: str) -> str:
    return (COMMANDS / f"{name}.md").read_text(encoding="utf-8")


def _template_frontmatter(command: str) -> tuple[str | None, str | None]:
    fields = extract_frontmatter_fields(read_command(command))
    return fields.get("description"), fields.get("argument-hint")


def read_doc(name: str) -> str:
    return (DOCS / f"{name}.md").read_text(encoding="utf-8")


def test_requirements_template_defines_authoritative_decision_record():
    content = read_doc("requirements-template")

    for marker in [
        "NEED-",
        "CON-",
        "DEC-",
        "OUT-",
        "OPEN-",
        "confirmed",
        "superseded",
        "User Evidence",
    ]:
        assert marker in content

    for entry_id in ["NEED-001", "CON-001", "DEC-001", "OUT-001"]:
        entry = content.split(entry_id, 1)[1].split("\n## ", 1)[0]
        assert "**Status**: open" in entry


def test_specify_creates_and_confirms_requirements_record():
    content = read_command("specify")

    assert "requirements.md" in content
    assert "create-new-feature" in content
    assert "stage summary" in content.lower()
    assert "confirmed" in content
    assert "Do not generate `spec.md`" in content


@pytest.fixture(params=["template", "claude", "codex"])
def specify_form(request, command_installation):
    """Apply discovery contracts to each form users actually receive."""
    paths = {
        "template": COMMANDS / "specify.md",
        "claude": command_installation / ".claude/commands/codexspec/specify.md",
        "codex": command_installation / ".agents/skills/codexspec-specify/SKILL.md",
    }
    return paths[request.param].read_text(encoding="utf-8")


def _specify_section(content: str, heading: str) -> str:
    assert f"\n## {heading}\n" in content, f"Missing specify instruction section: {heading}"
    section = content.split(f"\n## {heading}\n", 1)[1].split("\n## ", 1)[0]
    return " ".join(section.split())


def test_specify_prepares_facts_and_automation_before_questions(specify_form):
    """TS-001: establish setting and facts before substantive questioning."""
    content = specify_form
    preparation = _specify_section(content, "Prepare Discovery")
    assert "Before substantive discovery or questioning" in preparation
    assert (
        content.index("## Consult Project Profile")
        < content.index("## Prepare Discovery")
        < content.index("## Select Questions for the Automation Mode")
        < content.index("## Discussion Rules")
    )
    assert (
        preparation.index("Read `workflow.auto_next`")
        < preparation.index("Inspect the relevant current implementation")
        < preparation.index("Independently obtain accessible factual information")
    )


def test_specify_verifies_question_premises_before_classifying_functionality(specify_form):
    """TS-002: verify generic premises before selecting questions or classifying behavior."""
    preparation = _specify_section(specify_form, "Prepare Discovery")
    for obligation in (
        "actual behavior, callers, callees, and dependencies",
        "Before deciding whether a question or option is applicable, "
        "verify the premises that determine its applicability",
        "Do not infer the existence, implementation status, relationships, or impact of functionality "
        "solely from surface descriptions in requests, interfaces, names, or documentation",
        "Treat unverified premises as unknown",
        "Classify content or behavior as placeholder, unused, or functional "
        "only after inspection establishes that classification",
        "Use verified facts to answer factual matters already established",
        "Do not ask questions premised on functionality or relationships that inspection establishes do not exist",
        "If a real dependency creates a material scope or outcome choice, explain the relationship and ask the user",
    ):
        assert obligation in preparation
    assert (
        preparation.index("Inspect the relevant current implementation")
        < preparation.index("Before deciding whether a question or option is applicable, verify the premises")
        < preparation.index("Classify content or behavior")
    )
    assert "Do not infer working backend functionality from a frontend label or placeholder" not in preparation


def test_specify_obtains_accessible_facts_without_transferring_checks_to_users(specify_form):
    """TS-003: accessible sources and checks supply facts autonomously."""
    preparation = _specify_section(specify_form, "Prepare Discovery")
    for obligation in (
        "Independently obtain accessible factual information before requesting it from the user",
        "code, documentation, configuration, history, logs, tests, and other available tools and sources",
        "Within the task's scope and existing authorization, collect and investigate it first",
        "Do not ask users to locate information or perform checks the agent can perform itself",
    ):
        assert obligation in preparation


def test_specify_preserves_uncertainty_and_asks_only_necessary_gaps(specify_form):
    """TS-004: missing evidence does not establish absence or user intent."""
    preparation = _specify_section(specify_form, "Prepare Discovery")
    for obligation in (
        "Distinguish verified implementation facts, confirmed user intent, and unverified inferences",
        "An unsuccessful search does not prove absence",
        "If relevant code does not yet exist or cannot be inspected, state the available evidence and uncertainty",
        "inaccessible, contradictory, or inconclusive after targeted investigation",
        "briefly state what is known and the specific evidence gap",
        "ask only for the missing information necessary to proceed",
        "Collected facts do not substitute for user decisions",
        "Existing behavior does not automatically become a requirement to preserve it",
    ):
        assert obligation in preparation


def test_specify_bounds_investigation_and_reuses_evidence(specify_form):
    """TS-005: collect sufficient evidence without exhaustive or repeated checks."""
    preparation = _specify_section(specify_form, "Prepare Discovery")
    for obligation in (
        "Inspect only sources and execution paths needed for the current judgment",
        "Do not require a repository-wide audit or exhaustive diagnosis",
        "Stop when evidence is sufficient and reuse prepared evidence",
        "Supplement it only when scope changes, new evidence appears, or existing evidence is insufficient",
        "Do not repeatedly perform the same failed checks or indefinitely expand retrieval",
    ):
        assert obligation in preparation


def test_specify_reads_the_applicable_literal_true_setting_during_preparation(specify_form):
    """TS-006: read the checkout-local setting before deciding discovery depth."""
    preparation = _specify_section(specify_form, "Prepare Discovery")
    assert "Read `workflow.auto_next` from the applicable workspace's `.codexspec/config.yml`" in preparation
    assert "Default to disabled; only the literal boolean `true` enables it" in preparation
    assert "An absent setting, `false`, or any other value is disabled" in preparation


def test_specify_frontloads_foreseeable_downstream_user_decisions_when_enabled(specify_form):
    """TS-007: later-stage user decisions block enabled discovery completion."""
    mode = _specify_section(specify_form, "Select Questions for the Automation Mode")
    enabled = mode.split("**When enabled**", 1)[1].split("**When disabled**", 1)[0]
    for obligation in (
        "foreseeable specification, design, planning, and implementation consequences",
        "Resolve the user decisions those stages would otherwise require before final confirmation",
        "Explain verified facts and offer viable choices",
        "An item is not non-blocking merely because specification generation can proceed",
        "if a later automatic stage still needs a user decision, resolve it during discovery",
    ):
        assert obligation in enabled


def test_specify_keeps_staged_clarification_when_disabled_and_fact_finding_in_both_modes(specify_form):
    """TS-008: disabled mode avoids frontloading while factual duties remain shared."""
    mode = _specify_section(specify_form, "Select Questions for the Automation Mode")
    disabled = mode.split("**When disabled**", 1)[1]
    assert "retain normal staged clarification without moving every later technical choice into specify" in disabled
    assert "Current-state verification and autonomous fact-gathering apply in both modes" in mode
    assert "Do not produce complete design or implementation plans during specify" in mode


def test_specify_reserves_material_choices_for_users_and_equivalent_implementations_for_agents(specify_form):
    """TS-009: judge technical decisions by their actual user consequences."""
    mode = _specify_section(specify_form, "Select Questions for the Automation Mode")
    for obligation in (
        "The user decides choices affecting behavior, scope, compatibility, "
        "or important cost or maintenance trade-offs",
        "Independently select equivalent technical implementations that satisfy the same confirmed requirements",
        "Judge architecture and dependency choices by their actual consequences",
        "Do not require separate confirmation for every purely technical choice",
        "Do not infer user goals or preferences from collected facts",
    ):
        assert obligation in mode


def test_specify_requires_final_confirmation_and_resolved_downstream_choices_before_advancing(specify_form):
    """TS-010: preserve explicit final confirmation, one advance, and later stop rules."""
    mode = _specify_section(specify_form, "Select Questions for the Automation Mode")
    completion = _specify_section(specify_form, "Completion")
    advance = _specify_section(specify_form, "Auto-Next Chain Advance")
    confirmation = _specify_section(specify_form, "Stage Summary Confirmation")
    assert "all foreseeable downstream user decisions identified above are resolved" in completion
    assert "they cannot remain open or be deferred as non-blocking" in completion
    assert "Only after explicit confirmation" in confirmation
    assert "Do not treat silence or lack of objection as confirmation" in confirmation
    assert "user has explicitly confirmed the final stage summary (not each intermediate topic confirmation)" in advance
    assert "Do not auto-advance on intermediate topic confirmations" in advance
    assert "Emit exactly one notice line" in advance
    successor = "$codexspec:generate-spec" if "name: codexspec:specify" in specify_form else "/codexspec:generate-spec"
    assert f"Invoke `{successor} <feature-dir>` exactly once, then end this command" in advance
    assert "does not modify the Completion report" in advance
    assert "previously unforeseeable material decision appears downstream" in mode
    assert "stop and ask the user under the existing downstream rules rather than guessing" in mode


@pytest.mark.parametrize(
    ("command", "required_inputs", "trace_marker"),
    [
        ("generate-spec", ["requirements.md"], "Sources:"),
        ("spec-to-design", ["requirements.md", "spec.md"], "Covers:"),
        ("design-to-plan", ["requirements.md", "spec.md", "design.md"], "Covers:"),
        ("plan-to-tasks", ["requirements.md", "spec.md", "design.md", "plan.md"], "Covers:"),
    ],
)
def test_generation_commands_enforce_upstream_traceability(command, required_inputs, trace_marker):
    content = read_command(command)

    for required_input in required_inputs:
        assert required_input in content
    assert trace_marker in content
    assert "confirmed" in content
    assert "stop" in content.lower()
    assert "maximum of two" in content.lower()


@pytest.mark.parametrize("command", ["review-spec", "review-plan", "review-tasks"])
def test_review_commands_require_evidence_and_separate_advisories(command):
    content = read_command(command)

    for field in ["Evidence", "Location", "Mismatch", "Impact", "Remediation"]:
        assert field in content
    assert "Risk Advisories" in content
    assert "Design Opportunities" in content
    assert "Advisories do not affect" in content
    assert "same root cause" in content
    assert "Compatibility Score" in content
    assert "Quality Score" not in content


@pytest.mark.parametrize("command", ["review-spec", "review-plan", "review-tasks"])
def test_review_commands_remove_fixed_template_deductions(command):
    content = read_command(command)

    forbidden = [
        "Missing architecture diagram: -15",
        "Missing dependency graph: -10",
        "Technology without version constraint: -5",
        "Component without test task: -12",
        "Independent task missing [P] marker: -3",
    ]
    for rule in forbidden:
        assert rule not in content


def test_compatibility_score_is_derived_from_verified_defects():
    for command in ["review-spec", "review-plan", "review-tasks"]:
        content = read_command(command)
        for status in ["PASS", "PASS_WITH_WARNINGS", "NEEDS_REVISION", "BLOCKED"]:
            assert status in content
        assert "100 - 3" in content
        assert "79 - 8" in content
        assert "49 - 15" in content
        assert "Advisory" in content
        assert "does not affect the score" in content


def test_adjacent_commands_preserve_requirements_authority():
    clarify = read_command("clarify")
    analyze = read_command("analyze")
    implement = read_command("implement-tasks")

    assert "Update `requirements.md` first" in clarify
    assert "requirements.md" in analyze
    assert "end-to-end traceability" in analyze.lower()
    assert "requirements.md" in implement
    assert "explicit path" in implement.lower()
    assert "current branch" in implement.lower()
    assert "legacy spec-only" in implement.lower()
    assert "latest/only" not in implement.lower()
    assert "latest feature" not in implement.lower()


def test_implement_tasks_invokes_complete_feature_defect_gate():
    """The completion gate reviews the complete feature, including non-code files."""
    content = read_command("implement-tasks")
    compact = " ".join(content.split())

    assert "Final Code Review Loop" in content
    assert "/codexspec:review-code --feature <feature-dir>" in content
    assert "complete feature target" in compact
    assert "committed, staged, unstaged, and untracked" in compact
    assert "documentation and configuration" in compact
    assert "Do not pass `--audit`" in content
    assert "Do not pass a narrowed selector" in compact

    for legacy in [
        "no code to review",
        "analyzable source extensions",
        "CRITICAL, HIGH, and MEDIUM",
        "report-only",
        "maintainability, readability, or testability",
        "two-round limit",
        "fix-and-review rounds",
        "Quality Score",
    ]:
        assert legacy not in content


def test_implement_tasks_validates_result_envelope_and_review_topology():
    """Prose, scorecards, malformed output, and shared reviews cannot complete work."""
    content = read_command("implement-tasks")
    compact = " ".join(content.split())

    for field in [
        "schema_version",
        "mode",
        "verdict",
        "target",
        "requirements_coverage",
        "verification",
        "findings",
        "finding_counts",
        "review_coverage",
        "follow_up",
        "coverage_gaps",
        "coverage_gap_count",
        "review_context",
        "reviewers",
    ]:
        assert f"`{field}`" in content

    assert "exactly one `<review-code-result>`" in content
    assert "schema version `3`" in content
    assert "schema version `1`" in content and "reject" in compact.lower()
    assert "`mode: defect`" in content
    assert "target and feature context match" in compact
    assert "retained originating schema-v3 result" in compact
    assert "`requirements_coverage.status: complete`" in content
    assert "`verification.status: complete`" in content
    assert "`review_context: isolated`" in content
    assert "primary reviewer is `complete`" in compact
    assert "required specialist" in content
    assert "all P0-P3 counts are zero" in compact
    assert "prose cannot override" in compact.lower()
    assert "INCONCLUSIVE" in content
    assert "no undeclared fields" in compact.lower()
    assert "scope is exactly `target identity`" in compact.lower()
    assert "specialist:<profile>" in content
    assert "`INCONCLUSIVE` contains no admitted finding" in content
    assert "`uncommitted` and `commit` are not complete features" in compact
    assert "contract, partition, variant-search, or coverage-gap" in compact
    assert "every incomplete mandatory" in compact.lower()


def test_implement_tasks_carries_only_neutral_schema_v3_follow_up() -> None:
    content = read_command("implement-tasks")
    compact = " ".join(content.split())

    for concept in [
        "target fingerprint",
        "follow-up obligations",
        "originating target",
    ]:
        assert concept in compact.lower()
    assert "retain" in compact.lower()
    assert "objective" in compact.lower()
    assert "fresh isolated reviewer" in compact.lower()
    assert "all five" in compact.lower() and "passes" in compact.lower()
    assert "updated target" in compact.lower()
    assert "implementation reasoning" in compact.lower()
    assert "prior correctness conclusions" in compact.lower()
    assert "assertions that a repair succeeded" in compact.lower()
    assert "unresolved" in compact.lower() and "INCONCLUSIVE" in content
    handoff = content.split("#### 7.3b Retain Neutral Cross-Round Obligations", 1)[1].split(
        "#### 7.3a Scenario Coverage Self-Check", 1
    )[0]
    assert "follow_up.required" in handoff
    assert "follow_up.received" in handoff
    assert "status: unresolved" in handoff
    assert "verified" in handoff and "superseded" in handoff
    assert "remain applicable" not in handoff
    assert "remains applicable" not in handoff
    assert "root-cause variant searches" not in handoff
    assert "completed contract coverage" not in handoff


def test_implement_tasks_verifies_findings_before_test_safe_repairs():
    """Only reproduced findings are fixed, with verification appropriate to the artifact."""
    content = read_command("implement-tasks")
    compact = " ".join(content.split())

    assert "independently verify" in content
    assert "trigger, selected-change attribution, impact, and binding obligation" in compact
    assert "Do not edit for an unverified finding" in content
    assert "reproducing regression test" in content
    assert "red-green-refactor" in content
    assert "documentation and non-code configuration" in compact
    assert "applicable deterministic checks" in content
    assert "targeted checks and all project-mandated checks" in compact
    assert "green full-suite baseline" in content
    assert "fresh isolated reviewer" in content
    assert "complete feature target" in content


def test_implement_tasks_uses_progress_guards_and_only_pass_succeeds():
    """The loop is progress-based and every non-PASS terminal state remains blocking."""
    content = read_command("implement-tasks")
    compact = " ".join(content.split())

    for stop_guard in [
        "same defect survives two verified fixes",
        "two consecutive rounds make no substantive progress",
        "new product or architecture decision",
        "same independently refuted false positive recurs",
    ]:
        assert stop_guard in compact
    assert "transient `INCONCLUSIVE` cause" in content
    assert "retry it up to two times" in compact.lower()
    assert "reset the transient retry count" in compact.lower()
    assert "continue while substantive progress" in compact.lower()
    assert "final valid `PASS` envelope" in content
    assert "No finding may be deferred" in content
    assert "FAIL" in content
    assert "INCONCLUSIVE" in content
    assert "must not be converted to success" in content


def test_implement_tasks_preserves_per_task_tdd_and_issue_recording():
    content = read_command("implement-tasks")
    compact = " ".join(content.split())

    assert "TDD Workflow (Per Task)" in content
    assert "Review & Refactor" in content
    assert "Issue Recording" in content
    assert "green full-suite baseline" in compact
    assert "commits remain outside verdict logic" in compact.lower()


@pytest.mark.parametrize("language", ["de", "es", "fr", "ja", "ko", "pt-BR"])
def test_localized_guides_describe_requirements_first_workflow(language):
    guide = (ROOT / "docs" / language / "user-guide" / "commands.md").read_text(encoding="utf-8")
    workflow = (ROOT / "docs" / language / "user-guide" / "workflow.md").read_text(encoding="utf-8")

    assert "requirements.md" in guide
    assert "requirements.md" in workflow
    assert "specify" in guide.lower()
    assert "generate-spec" in guide.lower()
    assert "requirements.md" in guide[guide.lower().index("specify") :]


def test_document_templates_use_consistent_requirement_and_task_policies():
    spec = read_doc("spec-template-detailed")
    tasks = read_doc("tasks-template-detailed")

    assert "REQ-001" in spec
    assert "FR-001" not in spec
    assert "Sources:" in spec
    assert "Tests are required when" in tasks
    assert "only one primary file" not in tasks
    assert "single verifiable outcome" in tasks


def test_platform_scripts_share_feature_resolution_contract():
    bash_common = (ROOT / "scripts" / "bash" / "common.sh").read_text(encoding="utf-8")
    bash_create = (ROOT / "scripts" / "bash" / "create-new-feature.sh").read_text(encoding="utf-8")
    ps_common = (ROOT / "scripts" / "powershell" / "common.ps1").read_text(encoding="utf-8")
    ps_check = (ROOT / "scripts" / "powershell" / "check-prerequisites.ps1").read_text(encoding="utf-8")
    ps_create = (ROOT / "scripts" / "powershell" / "create-new-feature.ps1").read_text(encoding="utf-8")
    architecture = (ROOT / "docs" / "en" / "development" / "scripts-architecture.md").read_text(encoding="utf-8")

    assert "CODEXSPEC_FEATURE" in bash_common
    assert "[0-9]{4}-[0-9]{4}-[0-9]{4}" in bash_common
    assert "ASCII letters or numbers" in bash_create
    assert "Test-FeatureName" in ps_common
    assert "REQUIREMENTS" in ps_common
    assert "[string]$Feature" in ps_check
    assert "PathType Leaf" in ps_common
    assert '$featureId = "$timestamp$suffix"' in ps_create
    assert "ASCII letters or numbers" in ps_create
    assert "requirements.md" in ps_create
    assert "^[0-9]{4}-[0-9]{4}-[0-9]{4}[a-z0-9]{2}-" in ps_common
    assert "Sequential `NNN-name` identifiers are not supported" in architecture
    assert "Legacy compatibility applies to artifacts" in architecture
    assert "The full feature name identifies a workspace" in architecture


# --- Translation-catalog drift guards ---------------------------------------
# Regression for the bug where a redesign updated template frontmatter but the
# translation JSONs (the cache `codexspec init` copies from for non-English
# installs) were not synced, so re-running init kept regenerating stale
# descriptions forever. en.json is the canonical English catalog; localized
# JSONs must mirror its command coverage field-for-field.


def test_en_translation_catalog_matches_template_frontmatter():
    """en.json must exactly track every distributed command's template frontmatter.

    If a template's description/argument-hint changes, en.json must change with
    it or this test fails — forcing the author to also update the localized
    JSONs rather than silently leaving installs on stale strings.
    """
    en = json.loads((TRANSLATIONS / "en.json").read_text(encoding="utf-8"))

    for command_file in COMMANDS.glob("*.md"):
        command = command_file.stem
        if command not in en:
            continue  # command has no catalog entry (e.g. maintainer-only commands)
        description, argument_hint = _template_frontmatter(command)
        assert en[command]["description"] == description, (
            f"en.json/{command} description drifted from template:\n"
            f"  template: {description}\n  en.json : {en[command]['description']}"
        )
        if argument_hint is not None:
            assert en[command].get("argument-hint") == argument_hint, (
                f"en.json/{command} argument-hint drifted from template:\n"
                f"  template: {argument_hint}\n  en.json : {en[command].get('argument-hint')}"
            )


@pytest.mark.parametrize("language", ["zh-CN", "ja", "ko", "de", "es", "fr", "pt-BR"])
def test_localized_translation_catalogs_cover_every_command(language):
    """Every command cataloged in en.json must appear in each localized JSON with a
    non-empty description, and a non-empty argument-hint whenever en.json has one.

    This keeps `codexspec init` from regenerating a stale or missing description for
    any supported language.
    """
    en = json.loads((TRANSLATIONS / "en.json").read_text(encoding="utf-8"))
    localized = json.loads((TRANSLATIONS / f"{language}.json").read_text(encoding="utf-8"))

    cataloged = [
        command
        for command, value in en.items()
        if isinstance(value, dict) and "description" in value and (COMMANDS / f"{command}.md").exists()
    ]

    assert cataloged, "sanity: en.json should catalog at least one command"

    for command in cataloged:
        assert command in localized, f"{language}.json is missing command '{command}' (present in en.json)"
        assert localized[command].get("description"), f"{language}.json/{command} has an empty description"
        if en[command].get("argument-hint"):
            assert localized[command].get("argument-hint"), (
                f"{language}.json/{command} has an empty argument-hint (en.json declares one)"
            )


def test_command_templates_split_interaction_and_document_language():
    """Non-commit templates use the unified Language Preference block distinguishing
    interaction vs document language; commit-affected templates keep the commit-priority
    block unchanged."""
    # release-notes is a git-family delivery command whose generated content follows the
    # language.commit priority (per pr.md); it keeps the commit-language block, not the
    # interaction/document split.
    commit_templates = {"commit-staged", "pr", "release-notes"}

    for command_file in COMMANDS.glob("*.md"):
        command = command_file.stem
        content = command_file.read_text(encoding="utf-8")

        if command in commit_templates:
            # Commit path is unchanged (REQ-008): still references language.commit priority.
            assert "language.commit" in content, f"{command} lost its commit-language priority block"
        else:
            assert "language.interaction" in content, (
                f"{command} must reference language.interaction in its Language Preference block"
            )
            assert "language.document" in content, (
                f"{command} must reference language.document in its Language Preference block"
            )


# --- auto-next chain advance -----------------------------------------------
# `workflow.auto_next`: when enabled and a stage passes, a command auto-invokes
# the next command in the SDD chain (specify -> generate-spec -> spec-to-design
# -> design-to-plan -> plan-to-tasks -> implement-tasks). Mirrors the analyze
# auto-invoke pattern added in #17. The source templates live in
# templates/commands/; installed forms live under .claude/commands/codexspec/
# (slash) and .agents/skills/codexspec-*/ ($mention).

_AUTO_NEXT_SUCCESSOR = {
    "specify": "generate-spec",
    "generate-spec": "spec-to-design",
    "spec-to-design": "design-to-plan",
    "design-to-plan": "plan-to-tasks",
    "plan-to-tasks": "implement-tasks",
}


@pytest.mark.parametrize("command", list(_AUTO_NEXT_SUCCESSOR))
def test_chain_commands_have_auto_next_advance(command):
    content = read_command(command)
    successor = _AUTO_NEXT_SUCCESSOR[command]

    assert "Auto-Next Chain Advance" in content
    assert "workflow.auto_next" in content
    # Opt-in: only literal `true` enables (default false / backwards compatible).
    assert "only the literal value `true`" in content
    # Advances to the correct next command.
    assert successor in content
    # One-line transparency notice is emitted (DEC-004).
    assert "auto_next:" in content

    if command == "specify":
        # specify has no review loop; the gate is Completion / final confirmation.
        assert "Completion" in content
        assert "final stage summary" in content
        assert "not each intermediate" in content
    else:
        # Generation commands gate on the review verdict and stop on non-pass.
        assert "PASS" in content
        assert "PASS_WITH_WARNINGS" in content
        assert "NEEDS_REVISION" in content
        assert "BLOCKED" in content


def test_plan_to_tasks_auto_next_runs_after_analyze_and_is_nonblocking():
    content = read_command("plan-to-tasks")

    # analyze runs first (informational) and must not gate implement-tasks (CON-005).
    assert "do NOT block this advance" in content
    # No confirmation prompt before implement-tasks (DEC-001).
    assert "no confirmation prompt" in content
    # The auto-next section is placed after the analyze section.
    assert content.index("Automatic Cross-Artifact Analysis") < content.index("Auto-Next Chain Advance")


def test_implement_tasks_is_terminal_no_auto_next():
    """implement-tasks is the terminal stage; nothing auto-fires after it (REQ-007)."""
    assert "Auto-Next Chain Advance" not in read_command("implement-tasks")


@pytest.mark.parametrize("command", list(_AUTO_NEXT_SUCCESSOR))
def test_auto_next_section_synced_across_distribution_forms(command, command_installation):
    """The auto-next section is present in all three distribution forms: the source
    template (slash form), the installed Claude command under .claude/ (slash form),
    and the Codex skill under .agents/skills/ ($mention form). Guards self-bootstrap
    drift where a template is edited but a derived copy is not regenerated."""
    successor = _AUTO_NEXT_SUCCESSOR[command]
    template = read_command(command)
    claude_copy = (command_installation / ".claude" / "commands" / "codexspec" / f"{command}.md").read_text(
        encoding="utf-8"
    )
    skill_copy = (command_installation / ".agents" / "skills" / f"codexspec-{command}" / "SKILL.md").read_text(
        encoding="utf-8"
    )

    for label, form in [("template", template), ("claude", claude_copy), ("skill", skill_copy)]:
        assert "Auto-Next Chain Advance" in form, f"{command} {label} missing auto-next section"
        assert "workflow.auto_next" in form, f"{command} {label} missing workflow.auto_next"
        assert successor in form, f"{command} {label} missing successor {successor}"

    # Form-specific invocation syntax.
    assert "/codexspec:" in template
    assert "/codexspec:" in claude_copy
    assert "$codexspec:" in skill_copy


# ---------------------------------------------------------------------------
# Feature 2026-0808-21309w: analyze auto-remediation + test-scenario completeness
# ---------------------------------------------------------------------------


def test_analyze_auto_remediates_and_is_not_read_only():
    """TS-1/TS-4: analyze auto-remediates; the read-only constraint is gone; markers kept."""
    content = read_command("analyze")
    lc = content.lower()

    assert "auto-remediate" in lc  # REQ-001, REQ-003
    assert "this command is read-only" not in lc  # REQ-001 (old constraint removed)
    # Preserved detection markers (regression guard).
    assert "requirements.md" in content  # REQ-006
    assert "end-to-end traceability" in lc  # REQ-006


def test_analyze_never_modifies_requirements_and_acts_on_conflicts_only():
    """TS-2/TS-3: requirements is the untouched source of truth; conflict-only remediation."""
    content = read_command("analyze")
    lc = content.lower()

    assert "never modifies `requirements.md`" in content  # REQ-002 / OUT-001
    assert "completeness" in lc  # REQ-004
    assert "consistency" in lc  # REQ-005
    assert "only on conflicts" in lc  # REQ-005


def test_analyze_stays_artifact_only_no_code_level_check():
    """TS-12: analyze does not gain a tasks->code (code-level) check (REQ-006 / OUT-003)."""
    analyze = read_command("analyze")
    assert "tasks → code" not in analyze
    assert "tasks->code" not in analyze


def test_plan_to_tasks_mandates_test_scenarios_for_testable_tasks():
    """TS-5/TS-6/TS-7: scenarios mandated (incl. boundary/error), testable-only, derive-not-invent."""
    content = read_command("plan-to-tasks")
    lc = content.lower()

    assert "test scenarios" in lc  # REQ-007
    assert "boundary" in lc and "error" in lc  # REQ-007 / DEC-004
    assert "testable" in lc and "non-testable" in lc  # REQ-008 / CON-003
    assert "never invent" in lc  # REQ-009 / DEC-005


def test_plan_to_tasks_analyze_description_reflects_autofix_and_keeps_guards():
    """TS-8: analyze description updated to auto-remediation; ordering + guarded phrases intact."""
    content = read_command("plan-to-tasks")

    assert "analyze runs once and is read-only" not in content  # PLD-3
    assert "auto-remediate" in content.lower()  # REQ-003
    assert content.index("Automatic Cross-Artifact Analysis") < content.index("Auto-Next Chain Advance")
    # Existing test-guarded phrases must survive the edit.
    assert "do NOT block this advance" in content
    assert "no confirmation prompt" in content


def test_implement_tasks_has_scenario_coverage_self_check():
    """TS-9/TS-10: self-check inside the review loop; review-code untouched; still terminal."""
    content = read_command("implement-tasks")
    lc = content.lower()

    assert "scenario coverage self-check" in lc  # REQ-011
    assert "tasks.md" in content  # REQ-011
    assert "/codexspec:review-code --feature" in content  # REQ-013 (gate invocation unchanged)
    assert "does not modify `review-code`" in content  # REQ-013
    assert "Auto-Next Chain Advance" not in content  # terminal stage preserved


@pytest.mark.parametrize("command", ["analyze", "plan-to-tasks", "implement-tasks"])
def test_new_behavior_synced_across_distribution_forms(command, command_installation):
    """TS-11: each edited command's new marker appears in all three distribution forms."""
    marker = {
        "analyze": "auto-remediate",
        "plan-to-tasks": "test scenarios",
        "implement-tasks": "scenario coverage self-check",
    }[command]

    template = read_command(command)
    claude_copy = (command_installation / ".claude" / "commands" / "codexspec" / f"{command}.md").read_text(
        encoding="utf-8"
    )
    skill_copy = (command_installation / ".agents" / "skills" / f"codexspec-{command}" / "SKILL.md").read_text(
        encoding="utf-8"
    )

    for label, form in [("template", template), ("claude", claude_copy), ("skill", skill_copy)]:
        assert marker in form.lower(), f"{command} {label} missing marker {marker!r}"


# ---------------------------------------------------------------------------
# Feature 2026-1008-1952ti: review convergence (implement-tasks review loop)
# ---------------------------------------------------------------------------


def _review_loop() -> str:
    content = read_command("implement-tasks")
    loop = content.split("### 7. Final Code Review Loop", 1)[1].split("### 8. Auto-Dev Delegation", 1)[0]
    return " ".join(loop.split())


def test_implement_tasks_validates_schema_v3_members() -> None:
    """TS-12.1 - TS-12.3"""
    loop = _review_loop()
    assert "schema version `3`" in loop
    assert "reject schema versions `1` and `2` explicitly" in loop
    for member in ["`review_scope`", "`decided_by`", "`scenario_decisions`"]:
        assert member in loop
    assert "`review_scope.kind: complete`" in loop
    assert "no pending scenario decision" in loop


def test_implement_tasks_round_policy_is_incremental_then_complete() -> None:
    """TS-13.1 - TS-13.6"""
    loop = _review_loop()
    assert "/codexspec:review-code --feature <feature-dir>" in loop
    assert "The first review is complete" in loop
    assert "/codexspec:review-code --feature <feature-dir> --incremental-from <fingerprint>" in loop
    assert "last valid result" in loop
    assert "After an incremental `PASS`, run a complete review" in loop
    assert "Only a complete `PASS` satisfies 7.6" in loop
    assert "After a complete `FAIL`, return to incremental review" in loop
    assert "not a transient retry and not a failed round" in loop
    assert "Never pass `--decided-by`" in loop
    assert "There is no fixed round count" in loop


def test_implement_tasks_keeps_a_loop_ledger_outside_the_repository() -> None:
    """TS-14.1 - TS-14.3"""
    loop = _review_loop()
    assert "Keep the loop ledger at `loop.json` under the feature scope" in loop
    assert "`loops/<feature-id>.json`" not in loop
    assert "Record `producer_version`" in loop
    assert "incompatible even if the standards are unchanged" in loop
    assert "recheck unfinished work from code and formal documents" in loop
    assert "Never import another feature's ledger or results" in loop
    assert "review state store" in loop
    for item in [
        "round list",
        "last complete-review fingerprint",
        "`root_cause_class`",
        "retained follow-up obligations",
        "pending scenario decisions",
    ]:
        assert item in loop
    assert "Do not create repository-local review-state files" in loop


def test_implement_tasks_asks_once_and_records_scenario_decisions() -> None:
    """TS-15.1 - TS-15.5"""
    loop = _review_loop()
    decisions = loop.split("#### 7.3c Scenario Decisions", 1)[1].split("#### 7.4", 1)[0]
    assert "before the 7.5 transient-retry and persistent-`INCONCLUSIVE` handling" in decisions
    assert "structured-question tool" in decisions
    assert "ask in plain text and end the turn" in decisions
    assert "resume from the loop ledger" in decisions
    assert "new `OUT-xxx` entry" in decisions and "new `CON-xxx` entry" in decisions
    assert "Confirmation Log" in decisions
    assert "handled as a verified finding" in decisions
    assert "`CODEXSPEC_AUTO_DEV_DELEGATION`" in decisions and "stop state" in decisions


def test_implement_tasks_falls_back_on_the_incremental_baseline_gap() -> None:
    """Review round 1 F-003."""
    loop = _review_loop()
    assert "non-blocking gap whose scope is exactly `incremental baseline`" in loop
    assert "is a valid complete round" in loop


def test_implement_tasks_ledger_distinguishes_resumption_from_a_new_loop() -> None:
    """Resume unfinished work without importing correctness claims into a new loop."""
    loop = _review_loop()
    assert "Reuse a valid ledger to continue the same" in loop
    assert "unfinished review loop after interruption" in loop
    assert "A genuinely new review loop starts new" in loop
    assert "runtime state and must not inherit prior correctness claims" in loop
    assert "a new runtime ledger never resets its round IDs" in loop
    assert "If runtime state is missing or incompatible" in loop
    assert "use a fresh complete" in loop


@pytest.mark.parametrize(
    "relative",
    [
        "templates/commands/constitution.md",
        ".claude/commands/codexspec/constitution.md",
        ".agents/skills/codexspec-constitution/SKILL.md",
    ],
)
def test_constitution_exploration_modes_remain_available(relative, command_installation):
    base = ROOT if relative.startswith("templates/") else command_installation
    content = (base / relative).read_text(encoding="utf-8")
    assert '"label": "quick"' in content
    assert '"label": "deep"' in content
    assert "#### Quick Exploration Protocol" in content
    assert "When user selects `quick`, explore the following in order:" in content
    assert "When user selects `deep`, perform quick exploration PLUS:" in content
