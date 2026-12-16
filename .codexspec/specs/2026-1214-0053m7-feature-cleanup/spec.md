# Feature specification for feature cleanup

**Feature**: `2026-1214-0053m7-feature-cleanup`

## Context and goals

[Confirmed requirements](requirements.md) distinguish the copies used to verify
a single round from a feature's working directory and external review results.
A developer should be able to repair a feature across many rounds without keeping
every full copy. After work ends the developer needs an inventory, a way to
integrate valuable changes and control over what the assistant removes.

## User scenarios and acceptance criteria

### REQ-001 — Identify new temporary review copies

Sources: NEED-001, NEED-002, CON-003

**S1.** When two reviews of the same repository run concurrently, even on the
same commit, their temporary copies have separate round identities and observable
ownership and use information. Linked worktrees share the existing repository
store. Verification copies and regenerable build outputs stay separate from
results, receipts and evidence needed for another round. No bulk relocation occurs.

### REQ-002 — Release at verified handoff

Sources: NEED-001, NEED-002, CON-003, OUT-001

**S2.** In a workflow review the last consumer finishes, required evidence survives
outside the copy, and the caller verifies and accepts the result. Reclaim the
exclusive disposable data for that round, including after a finding. A standalone
review verifies its deliverable and independence before release. Reclamation
requires no manual cleanup invocation or successful final feature delivery.

**S3.** If verification is interrupted, evidence is incomplete, ownership or use
is unclear, a reproduction depends on the copy or the user requests retention,
keep it and state why. Never release another consumer's files or infer inactivity
from age. Report removal failures without changing the review verdict.

### REQ-003 — Select a bounded inventory

Sources: NEED-003, NEED-004, NEED-005, CON-001, CON-004, OUT-001

**S4.** A developer invokes `$codexspec:cleanup` or `/codexspec:cleanup`.
Show only the current repository. Allow a specific ordinary feature and a choice
of cache or branch/worktree scope. Respect both restrictions together. A missing,
invalid or ambiguous selector never widens the target. Explain evidence gaps.
Before authorization, leave files, registrations, index, refs, configuration,
processes and services untouched, including when launched from the target itself.

### REQ-004 — Distinguish historical caches by use and impact

Sources: NEED-002, NEED-004, CON-001, CON-002, CON-003

**S5.** Present verified idle, regenerable copies first. For old layouts inspect
available ownership and use evidence in place. Separate completed results and
logs no longer required by consumers. Warn that their loss can force a complete
review and require explicit selection. Identify active, unowned and unresolved
entries as retained. Never use a filename alone as evidence of disposal rights.

### REQ-005 — Assess ordinary feature state

Sources: NEED-005, NEED-006, CON-002, CON-004, DEC-001

**S6.** A merged worktree still has useful ignored assets, a modified test,
a redundant dependency tree and a service using its path. Report each distinct
consequence, checking commit ancestry, index, working files including hidden
local edits, untracked and ignored files, content, use and visible dependencies.
Require a reason for each preservation, regeneration or discard decision.

**S7.** Show a verified feature with just a local branch or a stale registration.
Reconcile Git's worktree list, branch identity, filesystem and CodexSpec records.
Only verified obsolete entries can be removed. Conflicting identities, pending
preparation, locks or unresolved users prevent removal. Preserve unrelated and
fixed workspaces, including their branches.

### REQ-006 — Execute the user's selected steps

Sources: NEED-004, NEED-006, CON-001, CON-002, CON-004, DEC-001

**S8.** Show concrete objects, estimates, risks, actions, order and verification
before asking for approval. Support authorization for some or all listed steps.
Require express consent for each sensitive category and its targets. Decline or
silence authorizes nothing. Recheck each action against the approved facts.
A new target, unexpected change or new risk pauses affected actions.

**S9.** If selected, preserve useful files at their intended destinations, commit
selected changes and integrate into the local default branch with the project's
checks and staged-commit procedure. Preserve unrelated staging and existing files.
Conflicts, unverifiable preservation or failed checks stop dependent deletion.
Do not archive whole directories. Stop or redirect a specified local dependency
only on express authorization and verify the result. Keep a directory still in
use or one that the invoking session cannot safely leave.

### REQ-007 — Remove local components independently

Sources: NEED-005, NEED-006, CON-001, CON-002, CON-004, DEC-001

**S10.** When the local default branch contains the feature tip, a verified,
authorized local removal can proceed before pushing. Distinguish known remote
state from stale or missing information. Allow retaining the branch when
removing the worktree. Remove only corresponding approved obsolete registrations.

**S11.** If the default branch lacks the original history, explain which commits
and changes are at risk, including squash or rebase cases. Keep the branch unless
the user specifically authorizes surrender of the disclosed history and any
unmerged changes. No such authorization extends to unrelated or undisclosed files.

### REQ-008 — Require separate remote authority

Sources: DEC-002, CON-001, CON-002

**S12.** A request to clean a repository does not authorize remote mutation.
Require an explicit remote request, a separate authorization for the named target
and a fresh check of the remote default branch and exact feature tip. If the
remote is unavailable, the target moved, containment is uncertain or changes
remain unmerged, leave that branch intact. Never push code in this operation.

### REQ-009 — Show verifiable outcomes

Sources: NEED-004, NEED-007, CON-001, CON-003

**S13.** For a partial failure, distinguish what completed, failed, was retained
and remains. Give an actionable explanation for each unresolved case. Show
measured directory changes where available and label uncertainty. Estimates
and usage changes do not guarantee equal gains in free space. On retry, inspect
surviving state and do not repeat completed actions blindly.

### NFR-001 — Protect evidence and unrelated state

Sources: NEED-001, NEED-005, CON-001, CON-002, CON-003, CON-004

**S14.** Redirection, an unexpected replacement, uncertain identity or unsafe
sharing must not cause removal outside the approved boundary. Preserve authored
specifications and human review records, other projects, unrelated checkout
content and existing review requirements. A missing incremental baseline retains
the prescribed full-review fallback. Never promote a failed check to success.

### NFR-002 — Deliver usable controls

Sources: NEED-003, CON-002, DEC-003, OUT-001

**S15.** In both initialized integrations and the Claude plugin, users with
Python 3.11+ and Git can use the bundled cleanup checks and operations without
a persistent CodexSpec installation. The assistant handles project-specific
judgment and authorization. Do not bypass unavailable checks or expand the
prerequisites of an existing review.

Users can add cleanup with the existing one-step project upgrade. Under
[DEC-003](requirements.md#dec-003--keep-the-existing-upgrade-command-for-previously-installed-clients),
a previous caller may replace a clean, committed customization at one of
the four new tool paths. Preserve its Git checks. A current caller protects
differing files it did not install. Preserve unrelated commands and local
edits during initialization and language changes.

### NFR-003 — Check the published menu and development bundle separately

Sources: CON-005

**S16.** Before release, the published menu remains valid for its tagged
source. The development distribution check separately rejects missing commands,
helpers and internal command exposure. The release instructions update the
menu and version only after publishing the matching tag. This feature does
not publish or change the active tag.

## Out of scope

OUT-001 excludes new settings, a public terminal command, scanning other
repositories, system cache cleanup, bulk cache migration, and automatic feature
integration or branch/worktree deletion. Normal worktree retention still applies.

## Open questions

None. The confirmed authorization, exception and remote rules apply independently.

## Requirements traceability

| Confirmed entry | Coverage |
| --- | --- |
| CON-001 | REQ-003, REQ-004, REQ-006, REQ-007, REQ-008, REQ-009, NFR-001 |
| CON-002 | REQ-004, REQ-005, REQ-006, REQ-007, REQ-008, NFR-001, NFR-002 |
| CON-003 | REQ-001, REQ-002, REQ-004, REQ-009, NFR-001 |
| CON-004 | REQ-003, REQ-005, REQ-006, REQ-007, NFR-001 |
| DEC-001 | REQ-005, REQ-006, REQ-007 |
| DEC-002 | REQ-008 |
| DEC-003 | NFR-002 |
| NEED-001 | REQ-001, REQ-002, NFR-001 |
| NEED-002 | REQ-001, REQ-002, REQ-004 |
| NEED-003 | REQ-003, NFR-002 |
| NEED-004 | REQ-003, REQ-004, REQ-006, REQ-009 |
| NEED-005 | REQ-003, REQ-005, REQ-007, NFR-001 |
| NEED-006 | REQ-005, REQ-006, REQ-007 |
| NEED-007 | REQ-009 |
| OUT-001 | REQ-002, REQ-003, NFR-002, Out of scope |
| CON-005 | NFR-003 |
