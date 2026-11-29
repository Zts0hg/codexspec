# Tasks: Supported Workflow Entries

**Authority**: [requirements.md](requirements.md), [spec.md](spec.md),
[design.md](design.md), [plan.md](plan.md).

## P1: Installation safety and inventory

- [x] T01: Implement inventory-based reconciliation, with failing behavioral regressions first.
  - Covers: REQ-003, NFR-002; Plan: P1; Design: D2, D3.
  - Paths: tests/test_command_retirement.py; src/codexspec/installations/retirement.py;
    src/codexspec/installations/upgrade.py; src/codexspec/installations/metadata.py;
    tests/test_installation_upgrade.py; tests/test_scan_cli.py; tests/test_review_standards.py;
    tests/fixtures/installation_upgrade_v1.py; src/codexspec/commands/installer.py;
    src/codexspec/integrations/codex.py; src/codexspec/**init**.py.
  - Dependencies: none.
  - Outcome: init/direct installers retire safe selected entries, and scan plans
    retirement inside its existing all-project preservation gate.
  - Test Scenarios:
    - S01: Clean recorded entries retire for Claude, Codex, and both, using arbitrary obsolete names.
    - S02: Missing retired files need no deletion; fresh installation needs no prior metadata.
    - S03: Staged and unstaged edits are preserved and reported.
    - S04: Untracked/ignored entries and non-Git projects are preserved and reported.
    - S05: Symbolic links, linked parents, hard links, occupied directories, and
      Windows reparse points are refused without touching their targets.
    - S06: Additional files in the former Codex skill directory survive.
    - S07: Changes after preparation are refused before deletion.
    - S08: Combined init refuses unsafe retirement before any project write or
      successful-installation metadata publication. Declining a command update preserves
      the old entry and reports incomplete installation without publishing metadata.
    - S09: Scan retires recorded obsolete entries; the pre-change caller does so with current target files.
    - S10: Scan preserves the complete project when any affected old entry is unsafe.
    - S11: Only selected integrations are retired; direct installers enforce the same rule.
    - S15: Missing/invalid metadata in an existing installation refuses before mutation.
    - S16: Metadata changes after preparation invalidate the plan.
    - S17: Unrecorded custom entries remain; unselected ownership records are not silently dropped.
    - S18: Copy, deletion, or final validation failure never publishes successful metadata.
  - Verification: focused pytest with real-Git fixtures, pre-change caller probe,
    and existing upgrade EOL-policy tests. No command-specific cleanup rules remain.

- [x] T02: Remove the command from authored distribution and current command contracts.
  - Covers: REQ-001, REQ-004, NFR-001; Plan: P1; Design: D1.
  - Paths: internal/command_templates/sources/quick.md; templates/commands/quick.md;
    templates/translations/*.json; src/codexspec/commands/installer.py;
    tests/commands/test_installer.py; tests/test_cli.py; tests/test_codex_integration.py;
    tests/test_sdd_workflow_templates.py; tests/test_worktrees_template.py;
    tests/test_specs_context.py; tests/test_review_standards.py;
    tests/test_maintainer_doc_tools.py.
  - Dependencies: T01.
  - Outcome: inventory, translations, and current behavior tests agree on supported commands.
  - Test Scenarios:
    - S12: Fresh Claude, Codex, and combined installs expose the supported command inventory.
    - S13: CLI lists supported names and correct totals/category counts.
    - S14: Standard auto_next/worktree/history behavior and constitution quick remain supported.
  - Verification: existing inventory/integration/workflow tests with supported-command fixtures.

## P2: Current documentation and generated forms

- [x] T03: Synchronize final-state content across languages and integration forms.
  - Covers: REQ-001, REQ-002, REQ-004, NFR-001, NFR-002; Plan: P2; Design: D1, D4.
  - Paths: README*.md; docs/*/getting-started/quick-start.md;
    docs/*/user-guide/workflow.md; docs/*/user-guide/commands.md;
    internal/command_templates/fragments/workspace-routing.md;
    src/codexspec/specs_context.py; src/codexspec/**init**.py; AGENTS.md; CLAUDE.md;
    generated templates/commands and installed Claude/Codex entries.
  - Dependencies: T02.
  - Outcome: current prose and navigation stand alone, without retirement/replacement
    explanations, while historical artifacts and unrelated Quick Start content remain.
  - Verification: translation skill plus semantic review for the affected selections,
    source regeneration, normal init, distribution consistency, targeted current-text
    inventory, and strict MkDocs build.

## P3: Verification and review

- [x] T04: Complete repository validation and record scenario evidence.
  - Covers: REQ-001, REQ-002, REQ-003, REQ-004, NFR-001, NFR-002; Plan: P3; Design: D1-D4.
  - Dependencies: T01, T02, T03.
  - Paths: affected tests, package archives in temporary output, feature verification.md.
  - Outcome: focused checks, ruff, fragment/maintainer checks, full pytest, documentation
    build, and package inventory checks pass; S01-S18 map to actual test evidence.
  - Verification: record command exit codes, counts, and explicit platform limitations.
    Confirm older specs and existing release history have no diff.

- [x] T05: Pass the isolated implementation review gate and retain its evidence.
  - Covers: REQ-001, REQ-002, REQ-003, REQ-004, NFR-001, NFR-002; Plan: P3; Design: D1-D4.
  - Dependencies: T04.
  - Paths: complete feature target; external review state; feature verification.md.
  - Outcome: implement-tasks scenario self-check and isolated review-code complete gate
    pass with no unresolved substantiated obligations.
  - Verification: parse required review envelopes, independently reproduce findings,
    repair verified defects, and rerun affected checks before fresh review.

## Coverage

| Plan / Requirement | Tasks / Scenarios |
|---|---|
| P1 / REQ-003, NFR-002 | T01, S01-S11, S15-S18 |
| P1 / REQ-001, REQ-004 | T02, S12-S14 |
| P2 / REQ-001/002/004, NFR-001/002 | T03 |
| P3 / All requirements | T04, T05 |
| D1 | T02, T03 |
| D2, D3 | T01 |
| D4 | T03, T04, T05 |

No unmapped tasks. Dependencies are sequential; no parallel agent implementation is required.

## Reopened installation work

Requirements CON-002 rejects the command-specific mechanism used by the first T01
implementation. T01 and T04 were reopened and are now complete against the general mechanism.
The current scenario mapping and verification evidence are recorded in verification.md.
T02 and T03 retain their completed distribution and documentation work. T05 is complete
after the fresh complete review. DEC-002 resolves OPEN-001; no unresolved obligations remain.

## Documentation review corrections

The complete review found outdated no-inventory migration promises in README.md
and docs/en/reference/cli.md, plus one outdated command count in CLAUDE.md. All three
passages are corrected and deterministic documentation checks pass. Production code
is unchanged; the required incremental and fresh complete reviews pass. T05 is complete.
