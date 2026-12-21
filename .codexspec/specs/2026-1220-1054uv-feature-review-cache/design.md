# Design — Review caches by feature

## Context

The [specification](spec.md) derives from the [final requirements](requirements.md).
The helper ships as a single standard-library Python file. Preserve that
boundary, the repository lock, existing review verdicts and branch operations.

## Architecture and components

### A — Round storage and continuity

Covers: REQ-001, REQ-004, NFR-001

The [runtime](../../../src/codexspec/cleanup_runtime.py) validates the repository
and allocates a fresh round under the full feature name or standalone scope.
Keep the `begin`, `bind-result` and `finish` interface. Bind the publication
to its repository, owner, scope and evidence. Store the review fingerprint
in records and keep the private work directory disposable only after verified
handoff. Inspect a published result even while its work is retained or its
release needs retry. A work-only operation cannot authorize result removal.

The workflow ledger records each exact round ID, content fingerprint, outcome
and outstanding checks. For compatible same-feature resumption, require the
selected round and claims to match. Record the producing CodexSpec version
in the round metadata outside the strict envelope and in the workflow ledger.
Use the active installation’s `installed_version` in `.codexspec/installation.json`
or the loaded plugin version supplied by its host. Missing, inconsistent or
changed version evidence, even with identical standards, triggers complete
coverage and re-establishment of open work from code and formal documents.
Ambiguous round evidence also requires complete coverage.
Old locations remain visible to cleanup only. Standalone rounds own their
work independently.

### B — Attribution and branch integration

Covers: REQ-002, REQ-003, NFR-001

Build the repository inventory before filtering. Keep the exact object ID,
location, feature branch, measured size, ownership and retention evidence
separate from merge status. Standalone and unattributed entries do not
inherit a branch. Attribute older results from consistent envelope, checkout,
manifest and ledger evidence. Check claims for internal consistency before
consulting Git objects. A root parent selector and its empty tree must agree
even after the original history becomes unavailable. Reject contradictions
in either the review checkout or the explicit feature checkout.

Share the existing default branch resolver, direct reference validation,
history checks and ancestry test within one inspection. A live feature tip
must be integrated into the local default branch. For both live and retired
branches require independent evidence of the exact feature in integrated
history through the exact authored feature directory. A branch still at
its starting base with no integrated feature work is unverified even if
its tip is an ancestor. A direct review needs no workflow artifacts.
Keep explicit null comparison endpoints distinct from omitted legacy fields.
Check coverage against the combined manifest and envelope scope.
Resolve a timestamp-only older ledger to a unique feature and verify its
claims against available output ownership. Keep this mapping available
after removal of selected reports. Record the default tip, feature identity
and branch evidence in the observation. Missing, ambiguous or inconsistent
proof leaves the affected resource protected. No fetch or branch mutation.

### C — Use, selection and removal

Covers: REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, NFR-001

Separate work-only reservations from published evidence. Classify each
by its own origin and private work marker. Normal handoff releases only
private work. Manual cleanup of an integrated feature may select a whole
verified publication including its own remaining work. Disclose that scope
before approval. Never expand a previous work-only grant to cover evidence.

For a feature, decide eligibility from attribution and integration alone.
Do not consult activity, reader lists, holds, completion fields or queues.
Use ownership evidence from the actual layout. A legacy temporary ID
describes work. It does not identify a modern result. Never replace a
removed output with another scope’s matching fingerprint. Direct reviews
can establish their own identity without membership in a workflow ledger.
Resolve an older ledger independently of selected results already removed.

For standalone reviews preserve activity and hold checks, including when
the caller returns to execute. Require a matching observation of the
selected location under the lock. Stop on changes to the approved object,
ownership or merge evidence. Remove selected reports before their ledger,
preserve unknown neighbors and prune only verified empty directories.

### D — Command responsibilities

Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, NFR-002

The [shared instructions](../../../internal/command_templates/fragments/review-lifetime.md)
describe per-round storage and handoff. The [review procedure](../../../templates/review-code/change-review.md)
selects compatible same-feature evidence only. The [workflow](../../../internal/command_templates/sources/implement-tasks.md)
keeps the ledger and self-contained records. Neither writer needs a previous
feature’s cache. The [cleanup command](../../../internal/command_templates/sources/cleanup.md)
shows a read-only inventory, explains the cost of a fresh complete review,
accepts approval for the listed locations or a subset, then reports each
outcome and measured space change. It cannot initiate a review or require
an upgrade, compare reports or rewrite formal documents.

### E — Regression fixtures

Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, NFR-003

Exercise S1–S8 with isolated repositories and cache roots. For S8, a feature
branch starts on an existing default commit. Record two reviews, commit the
feature documents, merge and retire its checkout, registration and branch.
Execute three selections from one proposal. Also exercise a missing branch
without evidence of integration, a newly created branch at its base, an unmerged
live tip, a version change with unchanged standards and a changed selection.
Verify generated command and helper parity for both integrations.

## Key design decisions

### Treat merge evidence independently of review versions

Covers: REQ-002, REQ-003, REQ-006, NFR-001

A review can precede the feature commit. PR #98’s reviewed HEAD was already
on the default branch. Its presence alone would incorrectly confirm a merge.
Require corroborated integration of the exact feature, and check ancestry of
the branch tip as well when available. This may retain historical entries whose origin cannot
be recovered. It preserves discovery without granting deletion by path.

### Separate the lifetime of evidence and temporary copies

Covers: REQ-001, REQ-004, REQ-005, REQ-006

A failed handoff may leave a report next to temporary work. Observe both
states while distinguishing automatic handoff and an explicit whole-round grant. Keep reinspection under the existing
lock and bind removal to the selected item. This avoids a new global index
and makes another report’s contents irrelevant to the decision.

## Requirements coverage

| Requirement | Components |
| --- | --- |
| REQ-001 | A, D, E |
| REQ-002 | B, C, D, E |
| REQ-003 | B, C, D, E |
| REQ-004 | A, C, D, E |
| REQ-005 | C, D, E |
| REQ-006 | C, D, E |
| NFR-001 | A, B, C |
| NFR-002 | D |
| NFR-003 | E |
