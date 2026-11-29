# Design: Supported Workflow Entries

**Related Spec**: [spec.md](spec.md)
**Confirmed Requirements**: [requirements.md](requirements.md)
**Status**: Ready for Planning

## Context

Supported existing installations have a recorded managed-file list (requirements
DEC-002). The pre-change scan planner already compares that list with target files.
The files-only worker protocol is sufficient; init needs the same general deletion
calculation and preservation checks. The command-specific implementation is replaced.

## Architecture & Components

### D1: Supported command sources and inventory

Covers: REQ-001, REQ-004, NFR-001

Remove the Quick authoring source and complete template, its metadata entry and
translation-catalog keys. Update counts and existing tests that enumerate supported
commands. Remove its mentions from current shared workspace/history instructions and
generated project guidance. Regenerate installed forms through the normal renderers
and installers. Keep supported commands and automation rules unchanged.

### D2: General installation reconciliation

Covers: REQ-003, NFR-002

Use the previous managed-file list minus the desired inventory to identify retirement
candidates. Scope installation updates to selected integrations and shared installation
files; direct integration installers reconcile their command entries only. Integration
prefixes and file forms define scope; no command names or retirement tables define it.
Remove the existing planning-command special cases along with the new ones.

Reuse installations/upgrade.py Plan, state, preflight, and apply_plan. A deletion plan
captures the original metadata as an input, validates all affected file states before
writes, and rechecks them at application. Apply the same path protection to every
managed file, including symbolic links, hard links, nonregular files, and Windows
reparse points. A tracked clean file may be removed only when its prior managed-file
record establishes ownership. Manifest checksums do not replace Git preservation checks.

For init, render the desired inventory in a temporary directory before project writes.
Validate existing metadata and all selected retirements. Obtain any existing command
update acceptance before applying deletions; declining required updates returns an
incomplete result without publishing metadata. Apply the prepared deletions before
copying current files. Direct integration installers use the same mechanism with their
command-entry scope; temporary render output has no previous inventory or existing
installation to retire. Retain extra files and directories; deleting an entry does not
require deleting its containing directory.

Fresh destinations create their initial verified metadata. An existing toolkit
installation with missing or invalid metadata is refused before writes. Detect existing
installation content from installation surfaces, not from the mere presence of project
configuration, requirements, or constitution files. No historical ownership recovery is
attempted. Unrecorded custom files are outside the deletion set.

Only publish a new complete record after desired files and required absences are verified.
Do not discard ownership records for unselected integration files or claim those files
were refreshed. If a selected update cannot produce an accurate complete record, retain
the previous record and report incomplete installation. Failures never bless a partially
updated tree as a successful current installation.

### D3: Scan upgrade integration and compatibility

Covers: REQ-003, NFR-002

Keep the existing generic old-inventory/target-inventory difference in prepare_plan.
Remove command-specific additions to that difference. Require usable metadata before
upgrading an existing installation in the maintained CLI; read-only discovery continues
to report missing metadata. Preserve the whole-project affected-path preflight.

Keep protocol 1 unchanged. An older caller with a complete inventory already computes
the same deletion set from the target release's files. Test that caller against the
new target output with recorded obsolete entries for both integrations. The previously
observed missing-inventory migration is excluded by requirements DEC-002; it is not
claimed to be repaired in previously installed executable code.

### D4: Current documentation and verification

Covers: REQ-002, REQ-004, NFR-001, NFR-002

Update all root README languages and applicable site pages as complete supported-product
documentation. Delete obsolete sections, rows, examples, anchors, and links without
replacement or migration prose. Preserve unrelated Quick Start and constitution
exploration text. Tests for current functionality select supported commands;
retirement regressions cover arbitrary command names and the removed entries. Historical specifications,
existing changelog records, and user-authored project instruction bodies are retained.

## Key Design Decisions

### Reuse affected-path Git validation

Covers: REQ-003, NFR-002

Use the existing deletion Plan and preflight rather than a new checksum database or
a copy of Git cleanliness logic. The installation inventory establishes ownership; Git establishes preservation
of local work. Unknown or non-Git states remain unchanged with a diagnostic. The trade-off is conservative refusal for untracked installation entries;
the confirmed preservation requirement explicitly permits refusal when safety is uncertain.

### Retire entries through installation, not manual derived-file edits

Covers: REQ-001, NFR-001

Source removal and normal installation retire generated copies. Fragment rendering
remains unaware of installation migrations. This respects repository ownership and
avoids adding maintainer behavior to end-user template execution.

### Retain only operational and historical references

Covers: REQ-002, REQ-003, NFR-002

The supported-product narrative stands alone. Internal retirement paths, tests, and
this feature's decision record may identify their subject; current product prose
does not narrate its removal. This implements both safe cleanup and final-state writing.

## Requirements Coverage

| Requirement | Design |
|---|---|
| REQ-001 | D1, D2, source ownership decision |
| REQ-002 | D4, operational/historical references decision |
| REQ-003 | D2, D3, Git-validation decision |
| REQ-004 | D1, D4 |
| NFR-001 | D1, D4, source ownership decision |
| NFR-002 | D2, D3, D4 |
