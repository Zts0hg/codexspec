# Design for feature cleanup

## Context

[Specification](spec.md) and [requirements](requirements.md) separate the
automatic lifetime of a review's disposable copy from the discretionary lifetime
of a feature. A session can start in a linked checkout and several sessions can
share one repository. A branch, its working files, the worktree registration
and the CodexSpec preparation record can each outlive other components.

## Architecture & components

### C1. Assistant command and decision boundary

Covers: REQ-003, REQ-004, REQ-005, REQ-006, REQ-007, REQ-008, REQ-009, NFR-001, NFR-002

`cleanup [--feature <full-name>] [--cache | --branches]` uses the selected
repository without creating a worktree. These explicit lifecycle operations
address existing resources in place. Ordinary authoring still uses normal
workspace routing. The agent selects the installed or plugin helper, inventories
only the requested scope, interprets evidence and proposes concrete actions.
No read path may allocate state, fetch, stage, install, run project code or stop
services. Separate remote queries require a request for that target.

Before execution show the exact objects, evidence and risks, including active
consumers, unique files and missing commits. Record the user's choices in the
interaction. A positive flag represents specific human authorization, never
permission inferred by the helper. For each selected action compare the approved
state again. Reinspect after intended changes and carry authority forward only
for expected, disclosed consequences. New differences need a decision.
Report partial results, retained items and residual work in the interaction
language. Never log secrets or dump file contents as routine diagnostics.

### C2. Private portable runtime and installation

Covers: REQ-003, REQ-006, REQ-009, NFR-001, NFR-002

A standard-library-only Python 3.11+ module in `src/codexspec/cleanup_runtime.py`
serves the assistant and review workflows. As with `commit_runtime.py`, install
identical bytes as `cleanup-helper.py` under `.codexspec/scripts/` and beside
Claude commands for the plugin. Use a verified absolute path with Python
`-I -S`. Ship the public command via the template pipeline. Publish its menu
entry through the release step in C7. Include the helper in installation rendering, metadata and
distribution checks. Keep maintainer tooling outside distributions.

Keep the protocol 1 worker and one-step previous-caller upgrade. The caller
checks Git state and applies the rendered files. A previously installed caller
can replace a clean committed customization at a new path under DEC-003.
The current planner checks ownership before writing. Exclude the new cleanup
name from legacy command moves and check the inventory before translating it.
Protect edited shared helpers before non-forced initialization.

One action per process, one UTF-8 JSON object in and one result out. Reject
unknown operations, malformed selectors, unexpected fields and incorrectly
typed approvals. Surface failed checks with a nonzero exit and reason.
An unavailable runtime cannot authorize destructive fallback. Existing review
protocols retain their independent evidence and verification requirements.

### C3. Review resource ownership

Covers: REQ-001, REQ-002, REQ-004, REQ-009, NFR-001, NFR-002

Resolve the current common Git directory and its existing SHA-256 storage key.
Use the platform cache location in the [review procedure](../../../templates/review-code/change-review.md).
Exclude checkout and Git storage from cache roots. A random round directory
under `rounds/` owns a private `work/` child and a separate owner record.
The record identifies the repository, round, optional feature, lifecycle and
a digest of a private release token. Never use a result fingerprint as an
exclusive round identifier. Keep results, logs needed later, caller ledgers
and independent evidence outside disposable data.

`begin` reserves a fresh active round before use, including baseline access.
The coordinator keeps its token away from review inputs. The caller supplies
the round to a workflow review and consumes all outputs before `finish`.
Standalone reviews own their handoff. Verify the round's identity, ownership
proof, consumer exit, evidence preservation and acceptance before releasing.
An explicit hold records retention. A missing handoff leaves active state
intact. A failed removal leaves visible residue. Serialize lifecycle changes
and manual cache mutations. Unknown or live users protect potentially shared
evidence. A cleanup error cannot replace any review outcome.

### C4. Inspection and approval snapshots

Covers: REQ-003, REQ-004, REQ-005, REQ-006, REQ-007, REQ-009, NFR-001

`inspect` returns scoped facts, reasons for protection, component sizes and
a digest for each actionable observation. Derive all target locations from Git
or the selected review root. Read Git with local overrides removed, optional
locks and filesystem monitors disabled, unambiguous refs and binary-safe names.
Cross-check the primary registration, common directory, ordinary feature name,
expected path, branch and existing CodexSpec record or authored feature evidence.
Never adopt a matching name alone. Include branches without a worktree and
verified stale records. An occupied path or pending preparation is protected.

Compare index entries, committed and actual tracked content, including hidden
index flags. Inventory untracked and ignored files and check worktree lock,
submodule and operation state. Use content digests and filesystem identity for
mutable inputs. Include evidence of missing history and known tracking state.
Keep age and directory labels advisory. Validate historical mirrors by provenance
and external results by their recorded identity. Preserve uncertainty. Explicit
feature scope excludes unattributed data. The agent also checks live users,
local task references, retention intent and business value, which Git cannot
establish. Never infer absence of use from a missing tool.

### C5. Local execution and integration

Covers: REQ-004, REQ-005, REQ-006, REQ-007, REQ-009, NFR-001

`apply` targets one approved item by scope, identity and snapshot. Rediscover
it under the applicable lock. Validate real path ancestry, root and file type,
including reparse points, before reads and mutation. Never follow links inside
a removed tree or cross into a mount. Fail closed on changes or unsafe sharing.
Separate temporary data from results requiring express approval. Remove only
individual verified entries, never a repository root or an arbitrary path.

The agent mediates project-specific preservation and integration. Use explicit
destinations, collision checks, independent content verification and existing
commit-staged analysis. Fast-forward a verified result when possible. For
divergence, prepare and verify an integration away from unrelated changes
before advancing the authorized default checkout. No incidental main-branch
commit, stash, blanket archive or substitution of another index. Verify approved
service changes and recheck remaining users. Resolve intended discards explicitly
before normal Git worktree removal. Require a safe independent session location.
Do not force-remove a worktree to bypass a changed inventory.

Use distinct actions for removing a verified worktree, a local branch with a
checked old tip and an obsolete CodexSpec record. Preserve a selected branch
when removing its directory alone. A local discard exception must name the
approved history. Never prune unrelated Git registrations. Reinspect after
failure and report the surviving components.

### C6. Remote deletion

Covers: REQ-006, REQ-008, REQ-009, NFR-001

For a specifically requested remote, bind the observed endpoint, symbolic
default, full feature ref and both tips. Refuse ambiguous destinations.
A separate request and authorization are mandatory. Re-read the actual remote
and establish ancestry with available Git objects before a single explicit
deletion refspec with a lease on the approved old tip. Abort on uncertainty,
movement, missing history or endpoint mismatch. Verify the result remotely.
No local discard exception applies. Report unavailable verification without
claiming success.

### C7. Published and prospective plugin checks

Covers: NFR-002, NFR-003

Keep the active selection bound to the published tag. Validate the upcoming
command set directly from distributed templates, installed files and helper
bytes, while preventing maintainer exposure. Check the actual tagged command
list when the reference is available. For shallow builds require an exact
offline selection for the pinned release or an exact match with the development
menu. Full-history CI must check the real reference. The release runbook updates
the menu with the version after tag publication. A command-set change requires
full CI under the existing reuse policy. No publication is part of this change.

## Key design decisions

### D1. Release by positive handoff

Covers: REQ-001, REQ-002, REQ-004, NFR-001

Size, timestamps and reviewer completion cannot establish the last consumer.
Per-round proof and explicit handoff limit peak accumulation without deleting
a shared baseline. Abandoned or unverified data can remain until inspected.
Keep existing result schemas intact and convey lifecycle state separately.

### D2. Keep judgment in the assistant and checks in a bundled helper

Covers: REQ-003, REQ-005, REQ-006, REQ-009, NFR-002

The user can decide a unique file is obsolete. A mechanical comparison can
only identify it. The assistant must document the decision and verify any
project-specific transfer. The helper supplies repeatable checks and restricted
operations. A standalone module adds a distribution check and removes the need
for a persistent CLI. No service or new third-party dependency is required.

### D3. Bind steps individually

Covers: REQ-004, REQ-006, REQ-007, REQ-008, REQ-009, NFR-001

Git, filesystems and processes do not offer a common rollback transaction.
Avoid broad prune commands and speculative backups. Revalidate per component
and disclose partial failure. Directory measurements may overstate freed blocks.
Local ancestry and explicit discard never confer remote permission.

## Risks and assumptions

Git and filesystem operations depend on a cooperative local environment.
The helper can detect changed inputs and coordinate its writers. It cannot
certify invisible external consumers or prevent arbitrary external processes
from racing the final operation. The agent must resolve known dependencies and
retain uncertain objects. Approved input does not authorize executing data from
a repository or cache as instructions. No unresolved product decisions remain.

## Requirements coverage

| Requirement | Design |
| --- | --- |
| REQ-001 | C3, D1 |
| REQ-002 | C3, D1 |
| REQ-003 | C1, C2, C4, D2 |
| REQ-004 | C1, C3, C4, C5, D1, D3 |
| REQ-005 | C1, C4, C5, D2 |
| REQ-006 | C1, C2, C4, C5, C6, D2, D3 |
| REQ-007 | C1, C4, C5, D3 |
| REQ-008 | C1, C6, D3 |
| REQ-009 | C1, C2, C3, C4, C5, C6, D2, D3 |
| NFR-001 | C1, C2, C3, C4, C5, C6, D1, D3 |
| NFR-002 | C1, C2, C3, C7, D2 |
| NFR-003 | C7 |
