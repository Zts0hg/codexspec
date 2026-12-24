# Feature specification for local cleanup

## Context and goal

A developer who has delivered a feature wants to keep the updated default
branch and chosen local files, and reclaim the remaining development space.
The following scenarios define success for both assistant integrations.
[Confirmed requirements](requirements.md) govern every scenario.

## Requirements and acceptance scenarios

### REQ-001 — Choose the work to clean

Sources: NEED-001, NEED-002, CON-001, DEC-001

**S1.** With two delivered features and a third in progress, invoking
`cleanup` makes no changes. The developer sees each feature's components,
integration evidence, proposed actions, risks and space estimates. The
recommended selection includes both delivered features. One approval can
cover either or both. Without approval there are no mutations.

**S2.** With `--feature <full-name>`, show only that exact feature. With
`--cache` or `--branches`, limit both inspection and changes to review
data or local Git work and its workspace records respectively. Reject invalid
or conflicting arguments without widening the selection.

### REQ-002 — Determine whether the work was delivered

Sources: NEED-003, CON-001, DEC-001, OUT-001

**S3.** If feature version A was merged, include it even after the default
branch advances, rolls back or reverts the change. Accept ordinary, squash
and rebase merges. Check ancestry, historical merge or pull request records,
or the integrated changes. If evidence is insufficient, identify the feature
and exact commit and accept the user's explicit confirmation of that merge.
Without evidence or confirmation, retain it. A deletion request alone is
insufficient. If B is added after A, invalidate A's confirmation and retain
the branch until B is merged. Do not create a merge ledger. Verify that
neither a successful merge nor confirmation bypasses S7–S8.

**S4.** A delivered feature whose branch and worktree are gone remains
discoverable from its cache and integrated feature records. A missing branch
alone or a branch still at its starting point proves no delivery.
A moved checkout with a renamed branch and outstanding work must remain
protected, including when Git allocated a distinct registration name.

### REQ-003 — Remove a selected feature cache in one operation

Sources: NEED-001, NEED-004, CON-001, DEC-001, DEC-002

**S5.** Locate the external cache root by the Git common directory path.
For an integrated feature, show its exact `features/<full-feature-name>/`
directory and size, even after a device change, an unfinished handoff or
a new clone at the same path. Explain the loss of original logs and the
possible need for a fresh complete review. Once approved, remove that
directory as a unit, including reports, evidence, private work and ledger.
A cached report naming another feature, missing metadata and an incomplete
ledger do not change this selection. No individual ownership check or
per-round approval is required. Retrying with only the ledger left must work.
Verify absence. Reject unsafe boundaries and changes since inspection.
Preserve adjacent directories, formal documents and actual user data.
This selection grants no authority to reuse a review result.

**S6.** At review handoff reclaim only disposable private work after the
required evidence is independent and all consumers have exited. Preserve
evidence and verdicts on failure. Separately list standalone reviews outside
a feature filter. Only completed idle standalone items can be explicitly
selected. Protect active and uncertain standalone work.

### REQ-004 — Account for local material

Sources: NEED-005, CON-001, DEC-001, DEC-003

**S7.** Given generated output, ignored personal material, duplicates and
untracked tests, inventory all of them plus staged and unstaged differences.
The agent explains each proposed disposition. Discard verified reproducible
output with the worktree. Deduplicate only verified equivalents. Transfer
local files to the default checkout and retain their ignored status.
Move uncertain material there safely, then analyze it and present a reasoned
recommendation for the user's decision. Verify preservation before removing
any source. Show safely readable changes even when removal is prohibited,
including a pending merge or a known operation with detached HEAD. List
submodule paths separately. List every discovered independent repository
root without entering it, even on locked or busy checkouts. If Git cannot classify a safe file list, keep
the list, explain what remains unknown and preserve the checkout. Never
treat an independent repository inside ignored output as disposable.

**S8.** For a destination collision or distinct staged and working versions,
present differences and choices first. Until the user resolves the conflict
and preservation is verified, retain the affected worktree and branch.
An unavailable destination or actual use also prevents unsafe removal.

**S13.** Block direct local dependencies. Flag potentially relevant complex
addresses, file-based configurations and reference expressions for the agent
to verify offline using read-only Git in the relevant checkout. When another
checkout uses the selected path, registration or branch, explain and retain
the affected item. Do the same when uncertain. A verified unrelated address
permits cleanup. A change after verification requires reassessment. Never
perform a fetch or push to test a dependency.

### REQ-005 — Deliver selected follow-up changes

Sources: NEED-006, CON-001, OUT-001

**S9.** A suggestion to commit leaves files unstaged by cleanup. When
the user requests a commit, the agent initiates and follows through on a
separate branch with only the approved material. Observe project checks,
staged commit analysis and approvals. Merge locally by default, verify
delivery and retire the additional workspace and branch. Any remote steps
require appropriate authorization. On failure preserve recoverable work
and explain what remains.

### REQ-006 — Finish and verify local cleanup

Sources: NEED-001, NEED-002, NEED-007, CON-001, OUT-001

**S10.** After preservation, leave the target from a safe independent checkout.
Remove the selected worktree and Git registration, local branch and matching
workspace record. Verify the selected components are gone. Handle verified
remnants individually. Leave all unrelated content, staging, other
repositories, protected workspaces and their branches intact.

**S11.** If a target changes or a step fails, pause affected actions and
verify what survived. Report completed removals, transfers and destinations,
retained and failed items, outstanding decisions and measured size changes
separately from disk free space. Resume from fresh observations. Repeating
cleanup after success performs no additional removal.

### NFR-001 — Keep the procedure small and understandable

Sources: DEC-001, DEC-002, DEC-003, CON-001, CON-003

The helper inventories files and enforces critical target, authorization,
boundary, delivery and preservation checks. The agent explains evidence,
decides what to recommend and coordinates execution using ordinary Git
capabilities. Both hosts, help and documentation describe the supported
workflow directly. Verify the published instructions and installed assets.

### NFR-002 — Reduce verification time without losing meaningful coverage

Sources: CON-002, DEC-001, DEC-003

**S12.** Review test intent individually. Preserve independently useful
checks, especially installation, upgrade, review handoff and platform
coverage. Retire only checks exclusive to canceled behavior. Exercise
repeated rules cheaply and retain real Git and filesystem scenarios for
user journeys and consequential failures. Compare like responsibilities
with the same method and machine across repeated measurements. Report a
significant reproducible decrease and effects on testing, commits, pushes,
merges and releases. Naming changes, skipped platforms and shifted costs
cannot establish improvement. There is no fixed percentage threshold.

## Out of scope and open questions

OUT-001 excludes original feature integration, discarding undelivered work,
remote branch cleanup and service management. Development completion
continues to retain worktrees. Only a separate invocation starts cleanup.
No open question blocks design.

## Requirements traceability

| Confirmed entry | Coverage |
| --- | --- |
| NEED-001 | REQ-001, REQ-003, REQ-006 |
| NEED-002 | REQ-001, REQ-006 |
| NEED-003 | REQ-002 |
| NEED-004 | REQ-003 |
| NEED-005 | REQ-004 |
| NEED-006 | REQ-005 |
| NEED-007 | REQ-006 |
| DEC-001 | REQ-001 to REQ-004, NFR-001, NFR-002 |
| DEC-002 | REQ-003, NFR-001 |
| DEC-003 | REQ-004, NFR-001, NFR-002 |
| CON-001 | REQ-001 to REQ-006, NFR-001 |
| CON-002 | NFR-002 |
| CON-003 | NFR-001 |
| OUT-001 | REQ-002, REQ-005, REQ-006, scope exclusions |
