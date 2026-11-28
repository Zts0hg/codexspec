# Design: Distill Version Management

**Authority**: [requirements.md](requirements.md), [spec.md](spec.md)
**Status**: Ready for implementation planning

## Architecture & Components

### C1: Distill orchestration and invocation origin

Covers: REQ-001, REQ-002, REQ-003, REQ-006, REQ-007, REQ-008; NFR-001, NFR-002.

Author behavior in internal/command_templates/sources/distill.md and retain the
complete generated templates and installed command/skill forms. An inherited
automatic origin is explicit invocation context, never inferred from whether a
user mentioned the command. Direct extraction/review stays manual.

Automatic capture checkpoints its selected workspace before writing, retains
the exact list and expected final SHA-256 of files it writes/deletes, and submits
only that list after extraction. An empty delta exits. Knowledge extraction and
semantic commit-message generation remain Agent work. Git input preparation and
validation are deterministic.

The automatic-capture caller owns submission; commit-staged's original invocation
still does not choose or stage files. Knowledge-message analysis uses its preview
mode, which never invokes distill. No new configuration switch or trigger is added.

### C2: Local knowledge-commit transaction

Covers: REQ-002, REQ-004, REQ-005, REQ-006; NFR-001, NFR-002.

Extend the existing standalone src/codexspec/commit_runtime.py. Its installed
byte-identical copies already serve both hosts without a persistent CLI. Add
small structured actions to checkpoint and prepare an explicitly owned profile
delta, then finalize it using the existing guarded_commit implementation.
No new dependency, package include, extraction engine or background service is
introduced.

A transaction lives in a protected OS temporary directory outside the repository.
It contains the original HEAD/branch identity, a copy of the original index,
pre-capture profile file hashes/cleanliness, prepared owned-file hashes and a
private analysis index. This is short-lived commit preparation, not persistent
deduplication state or a profile index. Every profile, index and temporary
metadata path must retain its canonical absolute identity; reject directory
redirects even when is_symlink is false. Lexical OS-temp ancestry alone does not
prove a transaction belongs to that path. The common guard applies before reading,
preparing, saving or removing metadata, preserving other genuine checkpoints.

The checkpoint treats pre-existing untracked/modified/staged profile files and
hidden index flags as caller-owned, including staged additions/rename destinations
absent from the worktree. Validate resolved containment (including Windows directory
junctions) and refuse symlinks,
multiply linked files, path escapes, unsupported profile paths and pending
merge/rebase operations for the knowledge submission. Extraction still follows
its existing file-safety rules even if submission cannot be prepared.

Preparation receives explicit changed paths and expected post-write hashes,
including null for deletions. It checks them against the checkpoint and current
files. It must not infer ownership from all currently dirty profile files.
A touched pre-existing dirty path or mismatching expected file causes an
incomplete submission, not a broader commit.

Build a private index from the checkpoint HEAD, adding only verified owned
paths. The preview snapshot contains workspace, index_file, head and tree.
The original user index is not selected for semantic analysis. Finalization
rechecks workspace/branch/HEAD, files, prepared tree, merge state and unrelated
staging while holding Git's native index.lock. Commit against a temporary copy
of the current caller index with only the owned paths staged, using guarded_commit's
existing paths-only mode. Verify unrelated entries remain equal, close the writer
handle and atomically publish the copy under that same lock. Never rebuild the
caller index from HEAD or include unrelated staged content. A competing Git writer
cannot replace owned staging between the check and commit. Failed attempts retain
the original index. Before commit creation, preparation records the locked original
index file's device/inode, time/size metadata and byte digest. Recovery updates
owned entries only when that exact file remains, proving publication was interrupted
before a later writer replaced or changed it. When the index changed, retain it.
After successful publication, save the completed marker; verified completed-request
replay is read-only even if the caller later stages a removal, revert or re-add.
Recovery never creates a duplicate commit. Before submitting to Git, retain the
full generated input message with the attempt. Completion binds a repeated request
to that submitted input plus the verified parent/tree/branch; it does not compare
the proposed message with native hook output. Configured prepare-commit-msg and
commit-msg hooks can legally modify the final message. Their edits remain intact
through ordinary/delegated replay and interrupted publication recovery.

### C3: Caller integration and inherited ownership

Covers: REQ-002, REQ-003, REQ-004, REQ-005, REQ-007, REQ-008; NFR-001, NFR-002.

Update the automatic-distillation sections of implement-tasks, commit-staged and
pr to pass automatic origin and the explicit selected workspace, with independent
local knowledge submission requested. Replace commit-staged's blanket prohibition
on Git state changes during distill with the narrow post-commit knowledge exception;
retain its original index and staging prohibitions.

Retain the original success outputs and conditions. No publication commands are
added. pr's restricted tool declaration must permit the local runtime actions
needed for knowledge submission, without adding a push operation.

In delegated auto-dev execution, retain its current workspace, token, Git lock
and prepared-feature commit ownership. Use C2's checkpoint/owned-delta validation,
then the existing _auto-dev-helper prepare-feature, commit-staged -p and
commit-feature protocol for the separate knowledge commit. prepare-feature receives
an optional distill object containing transaction and exact analysis; it retains
that binding in the helper-owned preparation payload and rejects changed paths,
content, original staging or tree. commit-feature revalidates that original capture
through the shared runtime while holding its established Git/ownership locks and
the native index lock. It retains helper-required message scope and sanitized Git
configuration. Its interrupted-completion path verifies the owner preparation and
completed capture before publishing the index. Do not invoke the ordinary dispatch
action directly in a helper-owned run. The required
scope comes from the selected finalizer, not a fixed message. The owning caller
asserts/renews ownership under its established rules.

### C4: Distribution and verification

Covers: REQ-001 through REQ-008; NFR-001, NFR-002.

Render opted-in command sources with the existing fragment tooling and regenerate
self-bootstrap entries through the installers, including the runtime's two
byte-identical installed copies and installation metadata. Keep templates,
runtime, installed bytes and targeted distribution tests synchronized. Do not
hand-edit generated .agents or .claude entries.

Use temporary Git repositories for behavioral tests: owned add/update/delete,
unrelated staged and unstaged changes, manual dirty profile paths, stale input,
hook modifications and successful retry, permanent failures, workspace/path
attacks, empty deltas, installed standalone invocation and no remote writes.
Template tests verify the origin, bounded recovery, preview/finalization and
auto-dev ownership instructions.

## Interfaces and State

Covers: REQ-002, REQ-004, REQ-005, REQ-006, REQ-007; NFR-001, NFR-002.

The existing helper entry accepts the following structured actions:

| Action | Input | Result |
|---|---|---|
| distill-start | No body; explicit working directory | Transaction path and checkpoint state |
| distill-prepare | Transaction; explicit path-to-expected-SHA256/null mapping | No-change or prepared snapshot, owned paths and required scope |
| distill-commit | Transaction; exact analysis snapshot; full generated message | Verified committed response or a precise preparation/commit error |
| distill-close | Transaction | Remove only owned temporary preparation files |

Validate body shapes and snapshot identity before mutations. Ordinary snapshots
and commit actions retain their existing protocol. The CLI adapter forwards
these actions to the same dispatch function as the installed standalone file.

Transactions retain the same pre-capture baseline across retries. Only a new
prepared tree can replace a stale prepared input. Failed attempts leave the real
index unchanged, so preparation/finalization require every current entry to equal
the original checkpoint, including genuinely missing entries. Missing keys in an
uninitialized prior-preparation map never authorize a staged deletion. Once commit
creation is verified, publication recovery follows the exact-file check above;
completed replays preserve all later caller staging.

If a successful commit is followed by a reporting/recovery interruption, record
and verify the completed HEAD/tree before deciding to retry; never create a
duplicate commit or automatically rewrite history.

## Key Design Decisions

### D1: Reuse the standalone guarded runtime

Covers: REQ-004, REQ-005, REQ-006; NFR-002.

Use the already shipped standard-library-only runtime rather than an
installation-dependent new CLI service or hand-written shell commit sequence.
The runtime already preserves hook/configuration behavior and validates exact
analyzed trees. Additional deterministic preparation serves file ownership,
not semantic extraction.

### D2: Separate analysis index; reuse Git paths-only finalization

Covers: REQ-002, REQ-004, REQ-005.

The analysis tree is HEAD plus this invocation's profile changes. Finalization
uses the existing guarded paths-only behavior also used by auto-dev feature
commits, rather than copying a private index over user staging. Pre-existing
dirty paths are conservatively excluded from automatic submission by failing the
attempt, retaining their bytes and continuing the caller. This favors ownership
over opportunistic commit success.

### D3: Bounded caller-owned recovery, no recursive capture

Covers: REQ-005, REQ-006, REQ-007; NFR-001.

The caller performs at most three total submission attempts. A hook-formatting
fix is inspected, reprepared and reanalyzed; transient command failures can be
retried when state remains valid. Never remove another process's lock, invent
Git identity, skip hooks, disable signing, install prerequisites, or repair
unrelated business code just to complete this additional commit.

Changing content invalidates the previous message/snapshot. Persistent or
unsafe failures leave records in place with a concise incomplete status and
return the original caller result. No retry requires user input or blocks
automatic advancement. The internal finalizer does not invoke distill; message
analysis uses preview only.

### D4: Preserve extraction and manual review

Covers: REQ-001, REQ-003, REQ-007, REQ-008; NFR-002.

Keep record content, review transactions, quality/vetting rules and existing
deduplication untouched. Submission starts only for explicit automatic origin.
Manual review does not gain Git actions. Nothing here adds pushes or PR creation.

## Requirements Coverage

| Requirement | Design coverage |
|---|---|
| REQ-001 | C1, C4, D4 |
| REQ-002 | C1, C2, C3, C4, D2 |
| REQ-003 | C1, C3, C4, D4 |
| REQ-004 | C2, C3, C4, D1, D2 |
| REQ-005 | C2, C3, C4, D1, D2, D3 |
| REQ-006 | C1, C2, C4, D1, D3 |
| REQ-007 | C1, C3, C4, D3, D4 |
| REQ-008 | C1, C3, C4, D4 |
| NFR-001 | C1, C2, C3, C4, D3 |
| NFR-002 | C1, C2, C3, C4, D1, D4 |

## Open Decisions

None. The transaction/action details are technical refinements of confirmed
ownership, analysis and non-blocking recovery requirements.
