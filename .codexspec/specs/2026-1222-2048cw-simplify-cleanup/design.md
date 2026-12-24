# Design for local feature cleanup

## Context

The [specification](spec.md) and [confirmed decisions](requirements.md) make
the whole delivered feature the usual selection. The two assistant hosts
share one procedure and one portable Python 3.11+ helper. Worktree paths,
review data and Git metadata already have separate locations.

## Architecture and components

### A. Assistant and selection

Covers: REQ-001, REQ-002, REQ-004, REQ-005, REQ-006, NFR-001

The maintained cleanup command groups read-only observations by exact full
feature name. It presents all delivered candidates, exceptions and costs,
then records the user's selected scope in the interaction. One approval can
cover multiple named actions. Only a predicted consequence of an approved
step can carry that approval forward to the next observation.

The assistant checks actual worktree users and accounts for every file,
including ignored material. Copy selected files to verified destinations in
the default checkout without overwriting existing data. Check bytes, mode,
intended use and ignore status before releasing sources. Resolve collisions,
index-only content, deletions and differing staged and working versions with
the developer first. Verify reproducibility before classifying output as
disposable. Keep unaccounted content in place. For safely moved uncertain
material give the user a recommendation and wait for a decision.

On a request to commit, use an independent branch and workspace based on
the default tip. Stage only the selected material, run applicable checks
and use the project's guarded commit workflow. Reconcile the delivered
files in the default checkout without disturbing unrelated material. Verify
the merge and retire the temporary workspace and branch. Report interruptions
and remaining steps. Respect remote authorization and project policy.

### B. Shared delivery evidence

Covers: REQ-001, REQ-002, REQ-003, REQ-006

Bind the merge decision shared by both inventories to the repository,
feature and current feature commit. Ancestry and integrated documents
are useful evidence. Historical integration records, verified pull requests
and squash or rebase comparisons can also establish a merge. The default
tip locates evidence during inspection. It has no role in the lifetime of
an established merge decision.

Use the existing agent assessment path for historical evidence or the
user's explicit confirmation when other evidence is insufficient. Show
the exact feature commit. Keep merge confirmation separate from removal
approval. Recheck the feature ref before acting. A new commit needs its
own evidence. Store no permanent merge ledger. Check the default checkout
separately when writing files or integrating follow-up work.

Reject an empty starting point as proof. After retirement use integrated
feature records and reconcile surviving registrations, including names
assigned by Git after collisions. Missing names alone prove nothing.

### C. Directory selection and review lifetime

Covers: REQ-002, REQ-003, REQ-006, NFR-001

Derive the shared store from the Git common directory path. Enumerate
its exact `features/<full-name>/` children. For manual removal, the root
path and feature name establish the scope, including cached reviews left
by a previous clone at that path. Do not consult individual ownership
claims, device history or the ledger for eligibility. Verify delivery
independently. Inspect size and tree identity without following redirects.
Protect independent repositories and actual user material. Under the
existing cache lock, recheck the current checkout, delivery and approved
snapshot. Remove only the observed directory. On interruption enumerate the
remaining contents, even a lone ledger, with no dependency on deleted proof.

Preserve `begin`, `bind-result` and `finish` for independent review handoff.
Retain the shared review instructions, private tokens, verified result
publication, audit receipts and consumer protections. Inspect standalone
rounds separately, requiring idle completed handoff and exact selection.
Manual selection never authorizes reuse, publication or automatic release.

### D. Local Git and preservation checks

Covers: REQ-001, REQ-002, REQ-004, REQ-006, NFR-001

Reconcile ordinary feature metadata, registered checkout, files, index
and local refs in the helper. Verify the checkout first, then use the
existing file walk to collect names. Classify them with Git before judging
removal. Keep the safe list if classification fails. A tracked submodule
is a path of its own. For a positively identified bisect or rebase use
the checkout's actual HEAD for comparison. Keep these checkouts protected.
Recognize independent Git storage including ignored output. Publish all
discovered roots in `repositories` before classification. Do not enter them.
Keep fixed and primary checkouts,
ambiguous identities, active dependencies and unsafe storage protected.
Require resolved changes and an explicit accounting of any remaining
disposable material before allowing the worktree to go. Never force a
dirty checkout removal. Recheck affected users and recoverable history.
Use local Git operations and verify the result under the workspace lock.
Worktree or missing registration, branch and residual record are successive
components. Reinspect between them. Remove the cache while delivery evidence
is available. Restrict every step to the user’s original scope.

Direct local readers block removal. For potentially relevant complex
configuration, identify the affected checkout and dependency for read-only
Git resolution by the agent. Capture the effective input for the current
decision. No network operations or trial transfers are needed. Preserve
targets when evidence is unavailable or a dependency is present. Ordinary
unrelated remotes do not require a separate decision.

### E. Distribution and verification

Covers: REQ-003, REQ-005, REQ-006, NFR-001, NFR-002

Keep the helper in `src/codexspec/cleanup_runtime.py` with its installation
utilities and no additional dependencies. Generate complete templates from
the maintained command sources and shared fragments. Use normal installation
for both hosts. Keep the plugin copy identical, the published marketplace
reference intact and language variants consistent.

Classify assertions by behavior. Use fast direct tests for rule combinations
and keep native Git, filesystem, process, installation and publication
checks where their behavior matters. Compare repeated matched runs on the same
machine, recording counts, cumulative case time and elapsed time separately.
Trace the unchanged execution paths of local hooks, CI and release gates.

## Interface contract

Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-006

Use the existing isolated helper with a single JSON object on stdin and a
single response. `inspect` takes `scope` (all, cache or branches) and an
optional exact `feature`. Rows contain identity, location, reason, measured
bytes when available, evidence and an operation with a snapshot when
actionable. `apply` requires that id, operation, snapshot and explicit
authorization. Recheck required dependency, delivery and preservation
evidence. No caller-supplied deletion path is accepted. The feature cache
operation is `remove-feature-cache`. Branch actions remain local.
For complex readers, return the checks needed for this item. Bind positive
evidence of independence to the reviewed inputs and the selected component.
Recheck before removal. An unqualified approval cannot override a direct
dependency, an unresolved check or a stale assessment. A failed
check blocks that action and requires fresh observations. Successful removals
return measured sizes and verified status. The assistant reports the actual
remaining inventory.

## Key design decisions

### Select the directory and retain short-lived identity checks

Covers: REQ-003, REQ-006

The full directory name identifies the unit the user approves. Depending
on a durable clone identifier or on surviving publications creates exceptions
after a restart or partial removal. Instead, accept that a fresh selection
includes all cached reports at that location. Recheck the live identities
during approval to protect against intervening replacement. This gives up
raw history on cleanup and may require another full review.

### Use Git facts and agent judgment together

Covers: REQ-002, REQ-004, REQ-005, NFR-001, NFR-002

An ancestry-only policy misses squash delivery. A Git implementation cannot
decide whether an ignored personal file is valuable. Keep narrow program
checks and explicit caller evidence. The agent must explain content-based
decisions, and uncertainty can leave work pending. This avoids maintaining
a general Git integration or remote deletion engine. Delegate complex
address and ref resolution to Git through the agent. More unusual cases
can require manual verification. Recreating Git’s configuration precedence
and checkout history in the helper would multiply expensive tests.

## Requirements coverage

| Requirement | Components |
| --- | --- |
| REQ-001 | A, B, D |
| REQ-002 | A, B, C, D |
| REQ-003 | B, C, E |
| REQ-004 | A, D |
| REQ-005 | A, E |
| REQ-006 | A–E |
| NFR-001 | A, C, D, E |
| NFR-002 | E |

No unresolved design assumptions.
