# Feature Specification: Distill Version Management

**Feature**: 2026-1128-1127lt-distill-version-management
**Status**: Ready for design
**Authority**: [Confirmed requirements](requirements.md)
**Created**: 2026-11-28

## Context and Goals

Automatically captured profile records can be left outside the last feature commit.
Give each automatic capture with actual file changes its own local commit while
preserving manual control, caller-owned files and the non-blocking capture contract.
This feature changes knowledge version management, not knowledge extraction or
remote publication.

An automatic invocation is one initiated by a development workflow or the ambient
capture rule. A manual invocation is a direct user request to distill or review
knowledge. A knowledge commit is the separate local commit of an automatic
invocation's profile delta: its additions, replacements and removals.

## ADDED Requirements

### REQ-001: Preserve manual control

Sources: NEED-001.

Manual extraction, review and consolidation must leave submission to the user.
They must not automatically stage or commit their results. Manual-review draft
persistence and explicit application remain unchanged.

**Acceptance**: A manual invocation that changes a profile file leaves the content
available without changing HEAD or adding anything to the user's staging area.

### REQ-002: Create one independent local knowledge commit per automatic change

Sources: NEED-002, CON-002.

Each automatic invocation with an actual net profile delta must arrange one
independent local commit, in its already selected feature, maintenance or delegated
auto-dev workspace. It must not combine that delta with a business-code commit or
amend an existing commit. No delta means no empty commit.

**Acceptance**: Two automatic invocations with different actual changes produce
two separate commits on success. A deduplicated invocation with no file delta
produces no commit. Only its own profile paths differ between each knowledge
commit and its parent.

### REQ-003: Retain the callers' invocation conditions and outputs

Sources: NEED-002, CON-001, CON-003, OUT-001.

Development-time automatic capture and successful implement-tasks wrap-up use the
same knowledge-commit behavior. commit-staged's successful ordinary execution
finishes its original commit first, then invokes automatic distill and its separate
knowledge commit. pr generates its description first, then invokes automatic
distill and its separate knowledge commit. Existing auto_distill configuration
conditions remain in force. Preview-only commit-staged invocations and unsuccessful
callers must not acquire a new distill trigger.

**Acceptance**: A successful ordinary commit followed by changed automatic distill
has the original commit followed by the knowledge commit. The original commit's
tree/message remain unchanged. A successful description retains its generated
content. Disabled wrap-up capture, preview-only calls and existing failure exits
do not gain a capture or knowledge commit.

### REQ-004: Preserve pre-existing work and staging

Sources: CON-002.

The automatic commit must include only this invocation's profile delta. Existing
staged or unstaged code, unrelated profile changes and manual-distill results must
not be included, discarded, reset or silently restaged. If the current delta
cannot be safely separated, retain the content and handle the automatic commit
as incomplete under REQ-006; do not broaden the commit to make it succeed.

**Acceptance**: An unrelated staged file retains its staged content and an
unrelated unstaged file retains its bytes. A profile file already dirty before
capture is never silently committed in full as this invocation's result. A
conflicting concurrent edit is retained and causes an incomplete knowledge
submission rather than an overwrite or expanded commit.

### REQ-005: Use exact staged analysis and existing commit validation

Sources: CON-003, CON-002.

The automatic-capture caller prepares the knowledge commit input. Invoke
commit-staged to generate a complete message from precisely that prepared input,
and execute through the existing guarded commit mechanisms. The original
commit-staged invocation must not choose extra files or repair the caller's
staging. A stale prepared input or hook-modified content requires renewed
preparation and message analysis before another commit attempt. Preserve hooks,
signing/configuration and workspace protections.

**Acceptance**: A changed input invalidates its old message/snapshot. Only a
verified committed response is reported as a completed knowledge commit. The
existing preview/finalization boundary remains intact.

### REQ-006: Automatically recover distill-content commit failures

Sources: CON-001, CON-002, CON-003.

Automatically handle recoverable failures occurring while committing distill
content and retry, without user interaction. Recovery is scoped to the knowledge
operation and must preserve unrelated work and commit validation. For example,
after a formatting hook changes the owned records, reprepare their corrected
content, analyze it again and retry. Do not retry indefinitely. If safe recovery
cannot complete, preserve the records and briefly report that their local
knowledge commit remains incomplete. Do not claim success, lose content or
roll back a completed business commit.

**Acceptance**: An owned-record formatting fix is reanalyzed and committed on
retry. Persistent failures terminate the knowledge attempt with content preserved
and an accurate concise status; the caller continues. Recovery does not attempt
to repair unrelated business-code commit failures.

### REQ-007: Prevent recursive distillation

Sources: CON-003.

Creating a knowledge commit must not cause another automatic distill invocation.
Message preview must likewise remain commit-free and distill-free. Existing
cross-trigger deduplication still handles later genuine development events.

**Acceptance**: One automatic capture with a delta performs one extraction and
one completed knowledge commit, with no nested capture caused by that commit.

### REQ-008: Keep all new version-management operations local

Sources: OUT-001.

Do not add remote pushes, PR/MR creation, merging or other publication. pr retains
its existing description-generation role.

**Acceptance**: All invocation and failure scenarios complete without any added
remote write operation.

## Non-Functional Requirements

### NFR-001: Preserve non-blocking caller semantics

Sources: CON-001.

Knowledge extraction, preparation, commit analysis and recovery must not become
a passing gate for the caller. An incomplete knowledge commit must not change
an implementation/review verdict, undo a successful business commit, alter a
generated PR description, suppress a later automatic stage, or prompt for a
product decision. Recovery must be bounded.

### NFR-002: Preserve existing store and runtime boundaries

Sources: NEED-001, NEED-002, CON-002, CON-003.

Retain current record formatting, one-record-per-file storage, knowledge
deduplication, manual review and workspace routing. Retain the existing supported
Codex/Claude integrations and standalone commit-validation availability; do not
make a persistent CodexSpec CLI a new prerequisite for installed distill behavior.

## Scenarios and Failure Boundaries

| Scenario | Observable result |
|---|---|
| Manual extraction or review changes records | Files change; automatic Git submission does not run |
| Development-time capture adds/updates/removes records | One independent local knowledge commit on success |
| Successful ordinary commit plus capture | Original business commit remains followed by a knowledge commit |
| Successful pr description plus capture | Description remains generated; separate local commit; no push |
| No substantive knowledge or no net file change | No empty commit |
| Caller has unrelated staged and unstaged work | Preserve it and exclude it from knowledge commit |
| Owned path already contains manual/concurrent edits | Do not silently include them; retain content and report incomplete if not safely separable |
| Hook rewrites only owned records | Reprepare, reanalyze and retry automatically |
| Recovery cannot complete | Brief accurate status; retained knowledge; unchanged caller outcome; workflow continues |
| Internal message preview or knowledge commit | No nested capture and no remote publication |

## Constraints, Out of Scope and Open Questions

All confirmed requirements constraints apply. No new remote behavior is added.
No change to record semantics or manual review is included. No product decision
remains open. Equivalent technical mechanisms for isolating and retrying owned
changes are design choices, not new user requirements.

## Requirements Traceability

| Confirmed entry | Specification coverage |
|---|---|
| NEED-001 | REQ-001; NFR-002 |
| NEED-002 | REQ-002, REQ-003; NFR-002 |
| CON-001 | REQ-003, REQ-006; NFR-001 |
| CON-002 | REQ-002, REQ-004, REQ-005, REQ-006; NFR-002 |
| CON-003 | REQ-003, REQ-005, REQ-007; NFR-002 |
| OUT-001 | REQ-003, REQ-008 |
