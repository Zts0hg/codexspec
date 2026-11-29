# Implementation Plan: Supported Workflow Entries

## Context and Scope

Implement [design.md](design.md) against [spec.md](spec.md). Preserve the final-state
editorial contract, supported workflow behavior, configuration, historical records,
and unrelated content. No release, merge, or remote publication is included.

## Plan-Level Decisions

Build retirement regressions before runtime changes, then remove the distribution
entry before normal regeneration. This makes deletion safety independently testable
and ensures regenerators do not reinstall the removed entry. Use the existing Python,
pytest, ruff, fragment, maintainer-document, and MkDocs tooling; add no dependencies.

## Implementation Phases

### P1: Installation safety and command inventory

Covers: REQ-001, REQ-003, REQ-004, NFR-002; Design: D1, D2, D3

Add tests/test_command_retirement.py with real-Git fixtures outside the checkout.
Replace src/codexspec/installations/retirement.py with the general inventory-difference
mechanism in D2. Integrate init preflight, acceptance ordering, deletion, and final
metadata verification; use the same command-entry reconciliation in direct installers.
Remove named planning-command and Quick cleanup conditions. Keep protocol 1 and
verify the pre-change caller with a complete inventory. Update historical migration
test fixtures to the supported metadata baseline; add missing/invalid-metadata refusals. Remove Quick source and
template, installer metadata, translation keys, and obsolete enumeration expectations.
Keep direct installer callers safe and diagnostics actionable.

### P2: Current documentation and generated surfaces

Covers: REQ-001, REQ-002, REQ-004, NFR-001; Design: D1, D4

Update internal/command_templates/fragments/workspace-routing.md and
src/codexspec/specs_context.py, current project guidance, all README variants and
applicable docs/<language> pages. Remove obsolete sections without explanatory
replacement. Use the repository translation/semantic-check skills for multilingual
maintenance. Update tests to exercise supported entries. Regenerate complete templates
and both installed integrations using the workspace runtime; regenerate maintainer
skills if their authored context changes. Never hand-edit generated commands.

### P3: Verification and independent review

Covers: REQ-001, REQ-002, REQ-003, REQ-004, NFR-001, NFR-002; Design: D1, D2, D3, D4

Run focused retirement, installation, inventory, context, and workflow tests. Run
ruff, distribution and maintainer checks, the full test suite, and strict documentation
build. Inspect built package command inventory and verify historical artifacts are
unchanged. Verify multilingual fidelity/navigation and run the implement-tasks
independent code-review gate, repairing substantiated findings and rerunning affected
checks. Record actual results and platform limitations in verification.md.

## Risks and Verification

Deletion requires real-Git tests for recorded arbitrary obsolete entries, staged/unstaged edits,
untracked content, missing Git, symlink/hardlink/reparse states, combined integrations,
and extra skill files. Test scan whole-project preservation, init failure before
writes, metadata-input races, declined updates, unselected ownership retention,
fresh installation, and missing/invalid existing metadata. Verify the actual pre-change
planner with current rendered files and both recorded obsolete integration entries. Reuse existing EOL-policy tests instead of duplicating unrelated validation.
Documentation verification checks actual rendered navigation and supported-command
lists, not merely text substitutions.

## Requirements Coverage

| Requirement | Design | Plan |
|---|---|---|
| REQ-001 | D1, D2 | P1, P2, P3 |
| REQ-002 | D4 | P2, P3 |
| REQ-003 | D2, D3 | P1, P3 |
| REQ-004 | D1, D4 | P1, P2, P3 |
| NFR-001 | D1, D4 | P2, P3 |
| NFR-002 | D2, D3, D4 | P1, P3 |
