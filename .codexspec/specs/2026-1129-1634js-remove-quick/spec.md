# Feature Specification: Supported Workflow Entries

## Context and Goals

The supported command set exposes the standard requirements, specification, design,
planning, task, and implementation workflow and its existing automation settings.
This change removes the standalone Quick entry and keeps installation updates safe.
Current product documentation describes the resulting supported workflow directly.

## Requirements

### REQ-001: Supported command inventory

Sources: NEED-001, DEC-001

The Quick command must be absent from shipped command templates, installer metadata,
command listings, and generated Claude/Codex entry points. No alias, forwarding entry,
or one-run automation replacement is introduced. Existing supported commands remain
available.

- Fresh Claude, Codex, and combined installations contain only supported entries.
- The package and marketplace command bundle do not expose the removed command.
- Unrelated `constitution quick` and ordinary Quick Start content remain functional.

### REQ-002: Self-contained current documentation

Sources: NEED-002, CON-001, OUT-001

Current README variants, site documentation, translated descriptions, generated project
guidance, and workflow instructions must accurately describe supported functions.
Remove obsolete command entries, examples, links, anchors, counts, and references.
The final prose must not explain the retired command, redirect its users, compare
against it, defend its absence, or introduce a special small-change instruction
because it was removed. Preserve useful surrounding content and navigation.

Acceptance: all supported languages and both integration forms agree with the
supported inventory; no dangling current-document links target removed sections;
unrelated uses of the word quick remain; historical records remain unchanged.

### REQ-003: Safe updates of existing installations

Sources: NEED-003, NEED-001, CON-002, DEC-002

Existing supported installations originate with a managed-file inventory. Updates
identify obsolete managed files by comparing that inventory with the target version's
files. Removing a command must not require command-name conditions or a manually
extended retirement list. Cover Claude and Codex entries and preserve unselected
integrations and unrelated files.

An existing installation with missing or invalid metadata is reported as unavailable
for a safe complete update; preserve its content without guessing ownership. Fresh
installations create verified metadata. Migration of installations that predate metadata
is outside support. A complete recorded inventory remains usable by previously installed
CLI versions through the existing scan --upgrade interface; no CLI-update prerequisite
or separate init migration is introduced.

Installation updates verify deletion safety before changing project files. Local
modifications, unreliable Git evidence, unsafe paths, or changing inputs prevent
cleanup and produce an accurate reason. Scan skips the entire affected project before
mutation when preservation cannot be established. Never publish a successful new
installation record before all required updates and removals are verified.

Acceptance scenarios:

1. Both integration forms retire a recorded, unchanged obsolete entry.
2. Arbitrary recorded obsolete command names use the same algorithm.
3. Recorded entries absent on disk need no deletion; unrecorded custom files survive.
4. Modified, untracked, unreadable, linked, or otherwise uncertain affected content
   is preserved with an accurate diagnostic and no unsafe project writes.
5. Extra files in a retired skill directory and unselected integrations survive.
6. Existing installation metadata missing or malformed is reported without mutation.
7. Fresh installation creates a complete inventory after verification.
8. The pre-change CLI removes recorded entries through the existing worker protocol.
9. Declined or failed updates do not publish a complete successful installation record.

### REQ-004: Existing workflow semantics

Sources: CON-001, DEC-001

The standard workflow, specify discovery behavior, auto_next enablement rules and
defaults remain unchanged. Removal does not turn automation on, simplify required
review gates, or introduce a new lightweight workflow.

Acceptance: existing automation behavior tests remain valid; no new option or implicit
automation setting is added.

## Nonfunctional Requirements

### NFR-001: Consistent distributed outputs

Sources: NEED-001, NEED-002

All authored, rendered, localized, and installed forms must be consistent. Follow
repository source ownership and packaging rules; maintainer authoring support does
not enter user runtime packages. Validate relevant checks before delivery.

### NFR-002: Preservation and truthful reporting

Sources: NEED-003, CON-001, OUT-001

Never treat absence of ownership or cleanliness evidence as permission to delete.
Preserve unrelated user files, existing configuration, historical specifications,
and existing historical release records. Runtime diagnostics may name a concrete
old installed path when needed to explain a cleanup failure; this does not introduce
a retired-command explanation into product documentation.

## Out of Scope

No lightweight-flow redesign, new invocation option, compatibility entry, migration
of installations created before metadata, historical rewriting, unrelated quick-named
functionality removal, release, push, or merge.

## Open Questions and Assumptions

None. Exact internal evidence collection is a design choice constrained by REQ-003;
it cannot weaken preservation or require deleting uncertain user content.

## Requirements Traceability

| Confirmed entry | Coverage |
|---|---|
| NEED-001 | REQ-001, REQ-003, NFR-001 |
| NEED-002 | REQ-002, NFR-001 |
| NEED-003 | REQ-003, NFR-002 |
| DEC-001 | REQ-001, REQ-004 |
| DEC-002 | REQ-003 |
| CON-002 | REQ-003 |
| CON-001 | REQ-002, REQ-004, NFR-002 |
| OUT-001 | REQ-001, REQ-002, NFR-002, Out of Scope |
