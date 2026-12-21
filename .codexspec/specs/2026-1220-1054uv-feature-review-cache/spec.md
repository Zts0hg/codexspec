# Feature specification — Review caches by feature

[Confirmed requirements](requirements.md) · `2026-1220-1054uv-feature-review-cache`

## Context and goals

A maintainer can find and clear the entire attributable review cache of a merged
feature after removing its checkout. Each feature owns its review history.
A round identifies one run. A fingerprint identifies the content it reviewed.
The formal record in the repository survives removal of every cache item.

## Scenarios and acceptance criteria

| ID | When | Expected outcome |
| --- | --- | --- |
| S1 | A direct or workflow review runs twice on the same code | Each run has its own result and private work. The workflow ledger associates each round with its verdict and outstanding work. A review without a feature stays separate. |
| S2 | A feature branch and checkout disappear | The exact feature query still lists attributable items and reports merge status. The repository query also lists unattributed entries separately. Missing branch evidence alone cannot establish a merge. |
| S3 | Several rounds or locations contain different reports or cover different code | Show each location, without comparing results to decide retention. All verified locations of the merged feature remain selectable. |
| S4 | A verified feature merge coexists with active or held rounds, pending queues or other reviews | Offer all attributable feature items. Unmerged or unverified features have no cache removal actions. Keep standalone reviews separate and protect active, held and uncertain standalone activity. |
| S5 | A loop is interrupted or the installation changes | Pending state never overrides feature integration. Resume compatible work only for the same feature. On upgrade use code and formal documents to recheck unfinished issues and run a fresh complete review. No old cache is needed to continue. |
| S6 | The user approves some or all proposed items | Check each removal, process selected results before the ledger, preserve unknown and unselected files, then report outcomes and measured changes. |
| S7 | Ownership, standalone use, merge evidence or the authorized object changes | Stop the affected operation. Preserve the object and identify the failed check. |
| S8 | The historical PR #98 checkout and branch are gone | The exact feature query finds the two historical reports and one ledger. Once merge and ownership are verified, a single approval can clear all three despite the absent legacy completion field. |

## Functional requirements

### REQ-001 — Store independent rounds and a feature ledger

Sources: DEC-001, NEED-001

`review-code` stores reports, machine records and evidence under the shared
external repository root at `features/<full-feature-name>/rounds/<round-id>/`.
Match the entire directory name in `.codexspec/specs/`. Use that feature even
for direct reviews. Reserve `standalone/` for reviews with no feature. Only
release the private disposable `work/` after handoff and exit of consumers.
`implement-tasks` keeps `loop.json` in the feature directory and identifies
each review by round ID. Preserve all verdicts and unfinished checks. Store
fingerprints only in records and the ledger, never as new directory names.

### REQ-002 — List caches by feature branch

Sources: NEED-001, DEC-002, CON-001

`cleanup` inspects current and historical locations in place. With
`--feature <full-feature-name>`, list all attributable rounds, results, logs,
temporary copies and the ledger for that feature alone. Without that filter
show the repository inventory, separating unattributed items. Report each
location, size, associated branch, evidence of ownership, merge status,
eligibility and reason for retention. Removing a branch, registration or
checkout cannot hide otherwise attributable entries. Missing or conflicting
evidence must be explained. Listing an entry grants no right to remove it.

### REQ-003 — Determine eligibility without comparing reviews

Sources: NEED-002, DEC-002, DEC-003, CON-001

For feature cleanup, verify branch ownership and merge into the repository’s
integration branch. A missing or unverified branch alone proves neither.
Offer every eligible location of the merged feature. Do not compare reports,
evidence across reviews, verdicts, reviewed versions or fingerprints to
decide eligibility. A verified merge establishes delivery. Offer the entire
verified feature cache, including historical ledgers with missing status,
active or held rounds, incomplete reviews and direct reviews without a
workflow ledger or workflow delivery documents. Unmerged and unverified
features have no removal actions. Preserve uncertain ownership.

### REQ-004 — Isolate ongoing reviews and recover unfinished work

Sources: NEED-002, DEC-001, DEC-002

For standalone reviews keep the existing use checks. Retain running, held
and uncertain reviews. Offer completed idle reports separately. Feature
cleanup ignores reservations, holds, queues, active readers and all other
occupancy indicators. Independent activity cannot veto a feature merge.

`review-code` and `implement-tasks` may reuse only compatible rounds
of the same feature. Check round identity and reviewed content. Ambiguity
requires a complete review. New features use repository code, tests and formal
documents. Older caches are for inspection and cleanup only. On an upgrade
during development, `implement-tasks` re-establishes unresolved issues from
authoritative records and rechecks them, and `review-code` performs a fresh
complete review. No preliminary cleanup upgrade is required.

### REQ-005 — Authorize exact actions

Sources: NEED-003, DEC-003

`cleanup` starts read-only. List risks, exact locations, estimated reclaimable
space and the risk that deleting evidence may require a fresh complete review.
Support one approval
for all eligible items or a subset. A merge never triggers cache deletion.
Authorization applies only to the selected locations.

### REQ-006 — Execute and report

Sources: NEED-002, NEED-003, OUT-001

Before each removal, revalidate the approved object, ownership, feature
integration and authorization. Check use only for standalone reviews.
On failure or change stop the affected steps. Process selected results
before the selected ledger. Preserve unknown and unselected
files. Prune only verified empty directories. Report removed, retained and
failed items, measured size changes and remaining work.

## Non-functional requirements

- **NFR-001** — Preserve verifiable feature and repository identity after
  worktree removal. Reject redirected paths, foreign copies, repository
  replacement and stale approvals. A path, name, commit or fingerprint alone
  cannot authorize removal. Sources: CON-001.
- **NFR-002** — Keep authored review and implementation records self-contained.
  Neither document depends on local cache links. Cache cleanup leaves project
  code and formal documents intact. Sources: CON-002.
- **NFR-003** — Verify S1–S8 across the three commands with regression tests.
  Treat PR #98 counts as fixture-specific. Sources: CON-003.

## Out of scope

No bulk migration, unconditional recursive deletion or rewriting of historical
feature documents. Preserve review acceptance, branch integration, worktree
and remote permissions. Sources: OUT-001.

## Open questions

None.

## Requirements traceability

| Confirmed entry | Coverage |
| --- | --- |
| NEED-001 | REQ-001, REQ-002 |
| NEED-002 | REQ-003, REQ-004, REQ-006 |
| NEED-003 | REQ-005, REQ-006 |
| DEC-001 | REQ-001, REQ-004 |
| DEC-002 | REQ-002, REQ-003, REQ-004 |
| DEC-003 | REQ-003, REQ-005 |
| CON-001 | REQ-002, REQ-003, NFR-001 |
| CON-002 | NFR-002 |
| CON-003 | NFR-003 |
| OUT-001 | REQ-006, Out of scope |
