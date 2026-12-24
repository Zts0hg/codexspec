# Code review record for local cleanup

## Current review status

- **Latest review** — [Round 16](#review-round-16), PASS.
- **Reviewed version** — sha256:2960501295405da78280e50ec2f453310df332778f13024bae256af62931dcbf.
- **Delivery** — Complete. [Final checks and limits](implementation.md#review-treatment-16).
- **History** — [Round 15](#review-round-15) verified the last open
  follow-up. Round 16 independently reviewed the complete change.
  The interrupted [round 7](#review-round-7) and its
  [subsequent correction](implementation.md#correction-after-round-7)
  remain part of the historical account.

## Review rounds

<a id="review-round-1"></a>

## Round 1 — complete review of 7a21af85e50d (FAIL)

CodexSpec 0.7.36. See the [treatment](implementation.md#review-treatment-1).
F-001 and F-002 have priority P1. F-003 through F-005 have priority P2.
F-006 has priority P3.

[P1]: implementation.md "P1 treatments by round"
[P2]: implementation.md "P2 treatments by round"
[P3]: implementation.md "P3 treatments by round"

### Verdict

**FAIL** — The selected workflow has unresolved directory protection, delivery and follow-up commit defects.

### Scope

The complete review used the default selector at /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1222-2048cw-simplify-cleanup on branch 2026-1222-2048cw-simplify-cleanup. HEAD, origin/main and the merge base were 735dafdcf5b848d79a78bcfec52e5eab29ab173a. No commit-only selector, parent or focus applied. Decision mode was reviewer. The explicit feature was .codexspec/specs/2026-1222-2048cw-simplify-cleanup. The complete target had 71 entries, 59 unstaged and 12 untracked, with no committed or staged delta. The codexspec-process-records-v1 projection withheld only .codexspec/specs/2026-1222-2048cw-simplify-cleanup/implementation.md and .codexspec/specs/2026-1222-2048cw-simplify-cleanup/review-code.md for separate validation. The remaining 69 entries were reviewed directly or verified against their generators. Fingerprint sha256:7a21af85e50d7a302911f45e3d3ab53d3c9cc97e5e8ed351b01a8b144c4b244b.

All selected changes were reviewed against the local delivery workflow.
The isolated primary covered the full selection. Two independent specialists
covered filesystem ownership and lifecycle, and Git and command execution.
The coordinator verified installation and tests in a separate copy.

The activated profiles were authorization/trust for explicit selections,
command/process execution for Git and helper calls, filesystem/path handling
for removal, parsing/configuration for requests and workspace routing,
persistence/state for cache ownership, concurrency/lifecycle for live writers,
public API/CLI compatibility for both hosts, network/provider behavior for
the removed operation and offline readers, secrets/injection for tokens
and configuration, and build/dependency behavior for packaging.

All seven dimensions applied. LOG and BUS covered delivery and file decisions,
SEC and CON covered boundaries, renewal and concurrent use, ROB covered retry,
PER covered the matched timing and MAI covered surviving proof handling.
COMMON, CHANGE, Python and shell standards applied. The remaining languages
and React have no affected implementation.

### Findings

[F-001][P1] src/codexspec/cleanup_runtime.py:1720 — The approved feature can include another repository

A round root inside an owned feature directory is a separate Git administration directory or checkout. Recursive removal can destroy another repository’s objects and references. RC-001 — The container check ends at rounds. Plain Git storage deeper in the feature payload passes the tree walk. Checked scope, rounds, round root, independent checkout, bare, linked and separate Git storage against the standalone path and disposable work mirrors. The round root lacks the corresponding check.

[F-002][P1] src/codexspec/cleanup_runtime.py:1916 — Removal can include data added during the approval check

A workflow writes loop.json after the helper enumerates the scope but while it hashes a large review. The new file can be erased even though the user never approved it. RC-002 — The digest uses one traversal. The deletion pass enumerates the directory again without checking the selected membership. Checked late ledger creation, edits to earlier reports, large work trees, begin/bind/finish locking and standalone protections. The lifecycle lock does not cover evidence writers.

[F-003][P2] src/codexspec/cleanup_runtime.py:1705 — One incomplete publication can veto a verified directory

A directory with an independent valid publication also contains an otherwise matching ownership record with no feature field. The entire directory becomes unavailable for cleanup or another reservation. RC-003 — The validation treats missing ownership evidence as an affirmative contradiction. Checked owner.json, review-origin.json, missing or invalid JSON, marker presence, genuinely contradictory claims and absence of any proof.

[F-004][P2] src/codexspec/cleanup_runtime.py:2998 — A completed rebase leaves cleanup blocked

After a feature is rebased onto a newer default tip and fast-forwarded, the original feature commits remain only in the checkout or branch logs. The delivered checkout and branch cannot be retired after their changes are verified. RC-004 — The delivery assessment covers the current tip. The recovery check accepts only commit reachability for earlier versions. Checked ORIG_HEAD, branch and worktree reflogs, FETCH_HEAD, missing registrations, ordinary ancestry, direct squash, genuinely unique history and a separate retained reference.

[F-005][P2] internal/command_templates/sources/cleanup.md:158 — A requested commit can be routed away from the temporary index

With ordinary isolation enabled, the separate follow-up branch does not have a managed workspace identity. The command cannot execute either the selected commit or a required merge commit in the prepared checkout. RC-005 — The command delegates execution to commit-staged, whose execution routing selects a different workspace and forbids index substitution. Checked the normal and merge paths, write_destination, isolation opt-out, preview-only analysis, and direct commit runtime calls in the mixed workflow test.

[F-006][P3] src/codexspec/cleanup_runtime.py:2959 — The proposal omits uncertainty about remote delivery

A local merge is eligible before it has been pushed. The user can authorize removal without the established warning about stale or absent tracking evidence. RC-006 — The local inventory lost its tracking facts and the assistant lost the accompanying disclosure when remote deletion was removed. Checked the branch, worktree and missing registration proposals on both hosts against the original cleanup DEC-001 and S10. Neither the no-push instruction nor the separate follow-up delivery permissions explain remote uncertainty.

#### Maintenance Suggestions

[M-001] src/codexspec/cleanup_runtime.py:478 — Simplify removal proof handling for direct files

The proof reader and recovery path still traverse retained directories although every live caller supplies direct files. Keep an ordered collection of direct proof files and restrict recovery to those files. Make it clear which files survive partial removal and eliminate unused directory restoration branches. RESULT_PROOF, WORK_PROOF, OWNER_PROOF and the cache marker all use direct files. proof_entries groups by directory and remove_proof recreates directories without a remaining caller. Preserve identity and spelling checks, mount and link protections, size limits, retry behavior and all public interfaces.

### Requirements Coverage

Complete for NEED-001 through NEED-007, DEC-001, CON-001 through CON-003 and OUT-001. The four partitions covered S1–S12 across selection and delivery, review storage, local files and Git, and distribution and timing. All partitions were assessed afresh.

### Verification Summary

- In the feature checkout, `.codexspec/scripts/review-context.sh --feature <absolute selected feature>` exited 0 and resolved 71 entries.
- In the isolated copy, `python -B internal/command_template_fragments.py --check-distribution` and `python -B -m internal.maintainer_doc_skills --check` each exited 0.
- In that copy, `ruff check --no-cache .` and `ruff format --no-cache --check .` each exited 0. Formatting covered 200 files.
- In that copy, `python -B -m pytest -p no:cacheprovider -q --tb=short` on delivery, Git, workflow, feature review cache and merge policy tests with `-k "delivery or equivalence or squash or c1_c4 or c2_ignored or c3_changed or c5_undelivered or preserve_ignored_material or cache_rechecks or delivered_scope or partial_feature or same_path_clone or new_feature_cache or changed_feature or standalone_use or standalone_audit or test_s15a_repository_helpers or test_s15a_each_catalog or test_whole_feature_directory"` exited 0 with 58 passes.
- Raw macOS test receipts show 12 serial and 4,520 parallel passes, with 102 pre-existing conditional skips. Four-worker timings fell from 1,201.16 to 286.13 and 302.01 seconds with the revised coverage.

The isolated checks preserved source status, tracked bytes, index and refs. No native Windows, Linux or PowerShell execution was available. No remote action was performed.

### Coverage Gaps

None.

<a id="review-round-2"></a>

## Round 2 — incremental review of 81fe99d4d9df (FAIL)

CodexSpec 0.7.36. See the [treatment](implementation.md#review-treatment-2)
and [round 1](#review-round-1). F-001 and F-002 have priority P1.
F-003 through F-006 have priority P2. F-007 has priority P3.

### Verdict

**FAIL** — The current workflow leaves material risks in checkout removal, ownership, delivery and hook enforcement.

### Scope

The incremental review since sha256:7a21af85e50d7a302911f45e3d3ab53d3c9cc97e5e8ed351b01a8b144c4b244b used the default selector at /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1222-2048cw-simplify-cleanup on branch 2026-1222-2048cw-simplify-cleanup. HEAD, origin/main and the merge base were 735dafdcf5b848d79a78bcfec52e5eab29ab173a. No commit-only selector, parent or focus applied. Decision mode was reviewer. The explicit feature was .codexspec/specs/2026-1222-2048cw-simplify-cleanup. The complete target had 71 entries, 59 unstaged and 12 untracked, with no committed or staged delta. The codexspec-process-records-v1 projection withheld only .codexspec/specs/2026-1222-2048cw-simplify-cleanup/implementation.md and .codexspec/specs/2026-1222-2048cw-simplify-cleanup/review-code.md for separate validation. The remaining 69 entries were reviewed directly or verified against their generators. Fingerprint sha256:81fe99d4d9df4e40035e0c6dbf4a2b2f8fdd9cb273c3849aca72f495faccc451.

All selected changes were reviewed against the local delivery workflow.
The isolated primary covered the full selection. Two independent specialists
covered filesystem ownership and lifecycle, and Git and command execution.
The coordinator verified installation and tests in a separate copy.

The activated profiles were authorization/trust for explicit selections,
command/process execution for Git and helper calls, filesystem/path handling
for removal, parsing/configuration for requests and workspace routing,
persistence/state for cache ownership, concurrency/lifecycle for live writers,
public API/CLI compatibility for both hosts, network/provider behavior for
the removed operation and offline readers, secrets/injection for tokens
and configuration, and build/dependency behavior for packaging.

All seven dimensions applied. LOG and BUS covered delivery and file decisions,
SEC and CON covered boundaries, renewal and concurrent use, ROB covered retry,
PER covered the matched timing and MAI covered surviving proof handling.
COMMON, CHANGE, Python and shell standards applied. The remaining languages
and React have no affected implementation.

### Findings

[F-001][P1] src/codexspec/cleanup_runtime.py:3179 — An ignored file can change before worktree removal

A user rewrites an approved ignored file during the index and dependency checks, or adds a new one after enumeration. Native removal can delete the new material. RC-001 — The final check compares only earlier names. The workspace creation lock cannot exclude ordinary file writes. Compared the snapshot, name check and Git call with the cache membership renewal, tracked and untracked protections and the missing-registration path.

[F-002][P1] src/codexspec/cleanup_runtime.py:1756 — A marked scope can claim a different feature’s publication

A separate, intact round moves to the same volume under a delivered feature that has a valid directory marker. An unrelated review can be removed with the approved feature. RC-002 — The marker short-circuits checks of affirmative ownership conflicts. Compared the same publication with and without the marker. Both owner and result can independently identify another feature, standalone review or repository. Checked reservation, inventory and removal.

[F-003][P2] src/codexspec/cleanup_runtime.py:1751 — A runtime change can invalidate the cache marker

Windows Python 3.11 and 3.12 expose the same directory creation time through different stat fields. A project can lose the ability to reserve or clean an existing directory. RC-003 — An optional field is compared to a timestamp even when one runtime records null. The comparison affects both Git and feature directory identity. Checked marked reservations, inspection and authorization and the unmarked publication path.

[F-004][P2] internal/command_templates/sources/cleanup.md:185 — A clean automatic merge can miss project hooks

A follow-up diverges and Git prepares a clean automatic merge without committing. An automatic merge policy can be bypassed before the fast-forward. RC-004 — The ordinary commit action cannot request the automatic merge hook adapter. Compared ordinary and resolved commits, automatic preparation, pre-merge refusal and post-merge notifications across the shared runtime, both installed hosts and merge hook controls.

[F-005][P2] src/codexspec/cleanup_runtime.py:1676 — A renamed branch can look retired

A registered feature checkout with outstanding changes moves to a different ref while only its records have reached the default branch. The cache proposal can cover the unfinished feature. RC-005 — The missing-ref case checks only the old ref in registrations and ignores the checkout path. Compared the cache and local Git paths for renamed, detached and genuinely retired checkouts. Rechecking delivery repeats the same omission.

[F-006][P2] src/codexspec/cleanup_runtime.py:3061 — A protected registration can hide working files

A verified ordinary checkout has readable files and index but also holds a private ref. The proposal omits the four file classes that can still be inspected safely. RC-006 — The destructive metadata check runs before the inventory. Checked private refs and unknown metadata against unsafe index layouts, dependencies and recovery history.

[F-007][P3] src/codexspec/cleanup_runtime.py:919 — A case-only change blocks handoff

On a case-insensitive volume the private directory spelling changes to Work. An approved release can report a changed directory or zero size and remain stuck. RC-007 — The subtree lookup uses a lexical path after ownership accepted the identical directory. Checked handoff with and without evidence, hold release, actual spelling on disk and a distinct case-sensitive sibling.

#### Maintenance Suggestions

None.

### Requirements Coverage

Complete for NEED-001 through NEED-007, DEC-001, CON-001 through CON-003 and OUT-001. The four partitions covered S1–S12 across selection and delivery, review storage, local files and Git, and distribution and timing. The review rechecked changed entries and affected contracts against the retained baseline. The 12 changed entries affect the shared runtime and generated hosts. All four partitions and all 69 selected entries were checked afresh with no carried coverage. FU-1-1 and FU-1-2 were verified for cache boundaries and late writes. FU-1-3 remains open on marked conflicts. M-001 was verified for ordered direct proofs, reverse recovery and file constraints. FU-1-4 and FU-1-6 were verified for recovery history and local tracking disclosure. FU-1-5 remains open for automatic merge policy despite the correct temporary index. The raw timing groups account for the added delivery tests and the full suite includes the new coverage.

### Verification Summary

- In the feature checkout, `.codexspec/scripts/review-context.sh --feature <absolute selected feature>` exited 0 and resolved 71 entries.
- In the isolated copy, `python -B internal/command_template_fragments.py --check-distribution` and `python -B -m internal.maintainer_doc_skills --check` each exited 0.
- In that copy, `ruff check --no-cache .` and `ruff format --no-cache --check .` each exited 0. Formatting covered 200 files.
- In that copy, `python -B -m pytest -p no:cacheprovider -q --tb=short` on delivery, runtime, Git, workflow, feature review cache and merge policy tests with `-k "delivery or equivalence or squash or c1_c4 or c2_ignored or c3_changed or c5_undelivered or preserve_ignored_material or cache_rechecks or delivered_scope or partial_feature or same_path_clone or new_feature_cache or changed_feature or standalone_use or standalone_audit or test_s15a_repository_helpers or test_s15a_each_catalog or test_whole_feature_directory or feature_nested_git or cache_changes_during_scan or feature_late_payload or incomplete_feature_claim or removal_proof_is_a_direct or approved_payload_with_hardlinks or private_local_clones or local_tracking_evidence or follow_up_uses_preview or local_proposal_distinguishes"` exited 0 with 90 passes.
- Raw macOS receipts show 12 serial and 4,553 parallel passes with 102 conditional skips. The two four-worker runs passed 1,407 cases in 359.30 and 391.40 seconds against 1,201.16 seconds at the base.

The isolated checks preserved source status, tracked bytes, index and refs. No native Windows, Linux or PowerShell execution was available. No remote action was performed.

### Coverage Gaps

None.

<a id="review-round-3"></a>

## Round 3 — incremental review of e9a3be12fb57 (FAIL)

CodexSpec 0.7.36. See the [treatment](implementation.md#review-treatment-3)
and [round 2](#review-round-2). F-001 through F-003 have priority P1.
F-004 through F-006 have priority P2. F-007 has priority P3.

### Verdict

**FAIL** — Attribution, last-minute edits and protected workspace discovery still have reproducible gaps.

### Scope

The incremental review since sha256:81fe99d4d9df4e40035e0c6dbf4a2b2f8fdd9cb273c3849aca72f495faccc451 used the default selector at /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1222-2048cw-simplify-cleanup on branch 2026-1222-2048cw-simplify-cleanup. HEAD, origin/main and the merge base were 735dafdcf5b848d79a78bcfec52e5eab29ab173a. No commit-only selector, parent or focus applied. Decision mode was reviewer. The explicit feature was .codexspec/specs/2026-1222-2048cw-simplify-cleanup. The complete target had 74 entries, 62 unstaged and 12 untracked, with no committed or staged delta. The codexspec-process-records-v1 projection withheld only .codexspec/specs/2026-1222-2048cw-simplify-cleanup/implementation.md and .codexspec/specs/2026-1222-2048cw-simplify-cleanup/review-code.md for separate validation. The remaining 72 entries were reviewed directly or verified against their generators. Fingerprint sha256:e9a3be12fb572816452744a25751fce5d23a78c3ff354de450647fa0c8f18e53.

All selected changes were reviewed against the local delivery workflow.
The isolated primary covered the full selection. Two independent specialists
covered filesystem ownership and lifecycle, and Git and command execution.
The coordinator verified installation and tests in a separate copy.

The activated profiles were authorization/trust for explicit selections,
command/process execution for Git and helper calls, filesystem/path handling
for removal, parsing/configuration for requests and workspace routing,
persistence/state for cache ownership, concurrency/lifecycle for live writers,
public API/CLI compatibility for both hosts, network/provider behavior for
the removed operation and offline readers, secrets/injection for tokens
and configuration, and build/dependency behavior for packaging.

All seven dimensions applied. LOG and BUS covered delivery and file decisions,
SEC and CON covered boundaries, renewal and concurrent use, ROB covered retry,
PER covered the matched timing and MAI covered surviving proof handling.
COMMON, CHANGE, Python and shell standards applied. The remaining languages
and React have no affected implementation.

### Findings

[F-001][P1] src/codexspec/cleanup_runtime.py:1784 — An unrelated ledger can be removed

A completed feature has its own marker or publication and a ledger moved from another feature. Cleanup can erase another feature’s pending decisions and recovery history. RC-001 — The ledger is consulted only as fallback evidence. Compared marked, unmarked, ledger-only and partial directories with the former moved-ledger protections and fresh apply checks.

[F-002][P1] src/codexspec/cleanup_runtime.py:1736 — Copied rounds evade the conflict check

A standalone or foreign round is restored under its own round ID inside an approved feature with a new directory number. Its only remaining publication can be deleted. RC-002 — The eligibility test for positive proof also filters out contradictory provenance. Compared both owner records independently and together, restoration, in-place moves, missing fields and changed devices.

[F-003][P1] src/codexspec/cleanup_runtime.py:3069 — Final metadata alone can miss a same-size edit

An approved ignored file is updated in place and its timestamp restored after scanning on Windows, where ctime can describe creation. The native removal still erases changed bytes. RC-003 — The post-scan comparison discards byte digests and relies on mutable time fields. Compared before-apply changes and changes during verification on checkout, registration, manual cache and final payload paths.

[F-004][P2] src/codexspec/cleanup_runtime.py:1751 — A separate Git volume can change device alone

The Git volume remounts while the marked cache remains on its original volume. Valid delivery cannot be reserved or cleaned. RC-004 — Attribution assumes the cache device changes with the Git device. Checked Git-only and cache-only remounts, both devices changing together, matching marked directories and contradictory repository claims.

[F-005][P2] src/codexspec/cleanup_runtime.py:3097 — A persistent worktree lock hides readable files

An ordinary checkout is locked with git worktree lock while its index and paths remain safe. The proposal has no staged, unstaged, untracked or ignored file list. RC-005 — A removal lock check preempts safe discovery. Compared persistent lock, unsafe index, active operation, private metadata, redirects and known changes.

[F-006][P2] src/codexspec/cleanup_runtime.py:1688 — A registered checkout can move with a renamed ref

A live feature with new commits is renamed and moved to a different parent. Its Git administration entry survives. The former name and location can appear retired despite the live registration. RC-006 — Retirement uses only current branch spelling and original worktree path. Checked each change separately, together and after verified retirement for both the cache and record paths.

[F-007][P3] src/codexspec/cleanup_runtime.py:427 — Ancestor case aliases block private mirror removal

Rounds or its ID changes spelling on a case-insensitive volume. A legitimate private Git copy can block the entire cleanup. RC-007 — Only the last component is checked as a physical alias. Checked all three components, both existing work spelling controls and different case-sensitive directories.

#### Maintenance Suggestions

None.

### Requirements Coverage

Complete for NEED-001 through NEED-007, DEC-001, CON-001 through CON-003 and OUT-001. The four partitions covered S1–S12 across selection and delivery, review storage, local files and Git, and distribution and timing. The review rechecked changed entries and affected contracts against the retained baseline. The 16 changed or added entries affected all four partitions. All 72 selected entries were reassessed without carried evidence. FU-1-3 and FU-2-7 were verified for missing fields, conflicting live publications and direct work aliases. Copied data, independent ledgers and separate volumes still require checks. Ordinary writes and renamed branches are accounted for. Five incoming checks remain open on the cases detailed above. FU-1-5 and FU-2-4 were verified for original-index execution, hook refusal, retry and the correct merge messages. The two installed helpers and both host copies agree with their sources. The timed set and full package tests were checked against raw receipts.

### Verification Summary

- In the feature checkout, `.codexspec/scripts/review-context.sh --feature <absolute selected feature>` exited 0 and resolved 71 entries.
- In the isolated copy, `python -B internal/command_template_fragments.py --check-distribution` and `python -B -m internal.maintainer_doc_skills --check` each exited 0.
- In that copy, `ruff check --no-cache .` and `ruff format --no-cache --check .` each exited 0. Formatting covered 200 files.
- In that copy, `python -B -m pytest -p no:cacheprovider -q --tb=short` on commit distribution, delivery, runtime, Git, workflow, feature review cache and merge policy tests with `-k "delivery or equivalence or squash or c1_c4 or c2_ignored or c3_changed or c5_undelivered or preserve_ignored_material or cache_rechecks or delivered_scope or partial_feature or same_path_clone or new_feature_cache or changed_feature or standalone_use or standalone_audit or test_s15a_repository_helpers or test_s15a_each_catalog or test_whole_feature_directory or feature_nested_git or cache_changes_during_scan or feature_late_payload or incomplete_feature_claim or removal_proof_is_a_direct or approved_payload_with_hardlinks or private_local_clones or local_tracking_evidence or follow_up_uses_preview or local_proposal_distinguishes or marked_cache or marker_windows or observed_work_directory or check_worktree_again or worktree_private_branch_reference or follow_up_automatic_merge or test_standalone_rejects_invalid_requests or remounted_separate_cache or private_git_under_work_spelling or index_replaced_during_file_walk"` exited 0 with 127 passes.
- Raw macOS receipts show 12 serial and 4,585 parallel passes with 102 conditional skips. Both four-worker runs passed all 1,439 cases in 320.29 and 292.87 seconds against 1,201.16 at the base.

The isolated checks preserved source status, tracked bytes, index and refs. No native Windows, Linux or PowerShell execution was available. No remote action was performed.

### Coverage Gaps

None.

**Round 3 verification note.** The resolver summary line in that report
repeats the previous count of 71. The validated manifest, scope and
inventory contain 74 entries, including three additional commit runtime
paths. The 72 included entries were covered. This clerical discrepancy
does not change the verdict.

<a id="review-round-4"></a>

## Round 4 — incremental review of 32c89bac873e (FAIL)

CodexSpec 0.7.36. See the [treatment](implementation.md#review-treatment-4)
and [round 3](#review-round-3). F-001 through F-004 have priority P1.
F-005 through F-007 have priority P2. G-001 blocks delivery.

### Verdict

**FAIL** — The clean test run misses ownership, recovery and file-preservation defects.

### Scope

The incremental review since sha256:e9a3be12fb572816452744a25751fce5d23a78c3ff354de450647fa0c8f18e53 used the default selector at /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1222-2048cw-simplify-cleanup on branch 2026-1222-2048cw-simplify-cleanup. HEAD, origin/main and the merge base were 735dafdcf5b848d79a78bcfec52e5eab29ab173a. No commit-only selector, parent or focus applied. Decision mode was reviewer. The explicit feature was .codexspec/specs/2026-1222-2048cw-simplify-cleanup. The complete target had 74 entries, 62 unstaged and 12 untracked, with no committed or staged delta. The codexspec-process-records-v1 projection withheld only .codexspec/specs/2026-1222-2048cw-simplify-cleanup/implementation.md and .codexspec/specs/2026-1222-2048cw-simplify-cleanup/review-code.md for separate validation. The remaining 72 entries were reviewed directly or verified against their generators. Fingerprint sha256:32c89bac873e60b6f0eb19f0a12e40fd04a46fffd3ca6ab0a0d89bc75ed1f44b.

All selected changes were reviewed against the local delivery workflow.
The isolated primary covered the full selection. Two independent specialists
covered filesystem ownership and lifecycle, and Git and command execution.
The coordinator verified installation and tests in a separate copy.

The activated profiles were authorization/trust for explicit selections,
command/process execution for Git and helper calls, filesystem/path handling
for removal, parsing/configuration for requests and workspace routing,
persistence/state for cache ownership, concurrency/lifecycle for live writers,
public API/CLI compatibility for both hosts, network/provider behavior for
the removed operation and offline readers, secrets/injection for tokens
and configuration, and build/dependency behavior for packaging.

All seven dimensions applied. LOG and BUS covered delivery and file decisions,
SEC and CON covered boundaries, renewal and concurrent use, ROB covered retry,
PER covered the matched timing and MAI covered surviving proof handling.
COMMON, CHANGE, Python and shell standards applied. The remaining languages
and React have no affected implementation.

### Findings

[F-001][P1] src/codexspec/cleanup_runtime.py:3182 — An ignored directory can contain a separate Git repository

An independent bare repository is stored under an ignored build directory and its files are included in the approved disposable list. Native worktree removal also deletes the independent repository. RC-001 — Repository boundaries are checked when walking feature review data but omitted for the worktree. The isolated bare clone contributed 20 ignored paths. A complete disposal request removed the checkout and the nested Git store. Compared cache storage checks, tracked files and untracked denials.

[F-002][P1] src/codexspec/cleanup_runtime.py:1772 — Restoring a foreign round with a suffix evades ownership checks

An intact round is restored inside a selected feature with a collision suffix on its directory. The foreign review becomes eligible for removal. RC-002 — A round name filter decides whether to consult claims even though every directory is in the deletion set. Compared canonical names, alternate valid IDs, different inodes and suffixed restorations. The restored foreign publication under a suffixed name was offered for removal.

[F-003][P1] src/codexspec/cleanup_runtime.py:1789 — Linked ownership records are treated as absent

A foreign round with unique work has a hardlink backup of its only ownership file. Other work can be removed under the receiving directory marker. RC-003 — A catch for incomplete publications also swallows refusal to read shared proof files. The isolated owner hardlink control produced an eligible selection. Checked both round records, loop ownership, the direct-file proof checks and the permitted payload links.

[F-004][P1] src/codexspec/cleanup_runtime.py:1822 — A replacement repository can inherit a cache on a different volume

A different filesystem contains a new repository at the same path with the same inode on a host without creation time. The replacement can obtain ownership of the original cache. RC-004 — The two identity tests use path and inode with either no birth time or a replay of the recorded Git device. An isolated second clone with substituted device and inode values and unavailable creation time passed the marker check while live repository identities differed. Compared ordinary rename, remount, replacement and standalone controls.

[F-005][P2] src/codexspec/cleanup_runtime.py:1850 — Partial removal can strand an authentic ledger

An unmarked publication survives a device change. Removal succeeds for the rounds but the ledger is temporarily busy. The next inspection cannot offer the remaining ledger for cleanup. RC-005 — The newly written marker preserves the current device alone and the last proof for the earlier ledger has disappeared. Injected a ledger unlink failure. After the rounds disappeared a fresh inspection was blocked. Compared same-device and earlier-marker proofs and genuinely conflicting ledgers.

[F-006][P2] src/codexspec/cleanup_runtime.py:1739 — A Git-assigned registration suffix can mask a live checkout

Git assigned a suffixed administration name due to another checkout. The original checkout was later moved and the feature branch renamed. The cache and workspace record can both look retired while the relocated checkout contains new work. RC-006 — The retirement check assumes a registered checkout has the original basename or an exact administration name. Native Git assigned a numeric suffix. The remaining checkout had a new parent, name and ref and both removal operations were offered. Compared each identifier separately and genuine retirement.

[F-007][P2] src/codexspec/cleanup_runtime.py:2331 — A pending clean merge hides an inspectable file inventory

After a clean merge stops before committing, the ordinary index remains readable alongside staged, modified, ignored and untracked files. The user sees a generic refusal and no file classes. RC-007 — An operation that prevents removal still blocks file discovery before the index and checkout can be inspected. A native no-commit merge had all four categories in Git status and no change list in cleanup. Compared resolved cherry-picks and reverts, persistent locks, private refs, unsafe indexes and active lock files.

#### Maintenance Suggestions

None.

### Requirements Coverage

Complete for NEED-001 through NEED-007, DEC-001, CON-001 through CON-003 and OUT-001. The four partitions covered S1–S12 across selection and delivery, review storage, local files and Git, and distribution and timing. The review rechecked changed entries and affected contracts against the retained baseline. Eight changed entries reached all four partitions and all 72 included entries were inspected afresh. The retirement checks fail on a suffixed Git directory. Marked and unmarked controls, independent volumes and partial retries were checked. FU-3-7 was verified for all three physical ancestor levels. FU-2-1, FU-3-3 and FU-3-5 were verified for late file writes and persistent worktree locks. Eight other incoming checks remain open. Both commit paths retain original-index checks and the automatic merge hook adapter. The installed source copies agree. The two matched timing receipts do not establish repeatability under comparable load.

### Verification Summary

- In the feature checkout, `.codexspec/scripts/review-context.sh --feature <absolute selected feature>` exited 0 and resolved 74 entries.
- In the isolated copy, `python -B internal/command_template_fragments.py --check-distribution` and `python -B -m internal.maintainer_doc_skills --check` each exited 0.
- In that copy, `ruff check --no-cache .` and `ruff format --no-cache --check .` each exited 0. Formatting covered 200 files.
- In that copy, `python -B -m pytest -p no:cacheprovider -q --tb=short` on commit distribution, delivery, runtime, Git, workflow, feature review cache and merge policy tests with `-k "refresh_payload_bytes or review_ancestor_spelling or feature_ledger_conflicts or remounted_separate_cache or check_worktree_again or locked_checkout_discloses or renamed_and_moved or marked_cache or test_marker_windows or observed_work_directory or test_standalone_rejects_invalid_requests or test_follow_up_automatic_merge_cli"` exited 0 with 36 passes.
- Raw macOS package receipts show 12 serial and 4,591 parallel passes, 102 conditional skips and full coverage of the measured suite. Four-worker runs passed all 1,445 cases in 574.12 and 1,174.53 seconds against 1,201.16 at the base. High host load limits the timing comparison. The unchanged 42-case control took 409.38 cumulative seconds in the slower run against 72.85 at the base.
- Isolated fixture probes for a pending merge, moved registration, foreign round, partial retry, nested Git directory, linked proof and simulated same-inode replacement exited 0. Their observations establish the findings above.

The isolated checks preserved source status, tracked bytes, index and refs. No native Windows, Linux or PowerShell execution was available. No remote action was performed.

### Coverage Gaps

[G-001] Blocking — The second run reached an observed one-minute host load of 160 on eight logical CPUs. Another comparable timing is required to establish repeatability on this build.

<a id="review-round-5"></a>

## Round 5 — incremental review of ea8b8548141f (FAIL)

CodexSpec 0.7.36. See the [treatment](implementation.md#review-treatment-5)
and [repeated comparison](implementation.md#revised-verification).
The preceding [round](#review-round-4) used the earlier ownership rule.
The [confirmed revision](requirements.md) changes manual selection and
Git dependency assessment.

### Verdict

**FAIL** — A concurrent publication can be lost, an old approval can survive outstanding work, two protected checkouts lose readable changes and a rewritten address can block an independent cleanup.

### Scope

The default selector used /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1222-2048cw-simplify-cleanup on branch 2026-1222-2048cw-simplify-cleanup, with the matching feature explicitly selected. HEAD, origin/main and merge base were 735dafdcf5b848d79a78bcfec52e5eab29ab173a. No individual commit, parent or additional focus was selected. The incremental review since sha256:32c89bac873e60b6f0eb19f0a12e40fd04a46fffd3ca6ab0a0d89bc75ed1f44b used reviewer decisions. The complete feature fingerprint is sha256:ea8b8548141ff92218df3ce1376098622ddb4ca380e6a926e70fbd53d49343cb.

The 74 entries comprise zero committed, zero staged, 62 unstaged and 12 untracked changes. Reviewers examined 57 entries and verified 15 through their generators and checks. The codexspec-process-records-v1 projection withholds only `.codexspec/specs/2026-1222-2048cw-simplify-cleanup/implementation.md` and `.codexspec/specs/2026-1222-2048cw-simplify-cleanup/review-code.md` for separate archive validation. There were no uninspectable entries.

The 33 changed entries reach all four partitions through common discovery, approval, instructions and tests. No coverage was reused. An isolated primary and separate filesystem and command-execution specialists completed the five passes over selection and delivery, review lifecycle, local Git and follow-up commits, distribution and cost. They covered all five contracts.

Approval and destructive operations activated authorization, trust, paths, persistence and concurrency checks. Git arguments, configuration, revisions and hooks activated process, parsing and injection checks. Address resolution and the no-transfer rule activated provider and secret handling. Host commands, installed copies, public selectors and test responsibilities activated compatibility and build checks.

The index, common and change standards applied. All seven dimensions were completed. LOG and BUS traced current tips and delivery. SEC and CON traced private files and replacement during removal. ROB checked partial retry and missing discovery. PER compared matching workloads. MAI identified a redundant lifecycle transition. Python and shell standards covered file descriptors, exceptions, subprocess arguments and hook modes. Other listed languages and React have no affected implementation.

### Findings

[F-001][P1] src/codexspec/cleanup_runtime.py:587 — A new publication can be deleted under the previous approval

A writer replaces the sole loop.json while the helper hashes the already open old file for the last time. Removal reports success and deletes the unapproved replacement. RC-001 — The final digest belongs to the open file but unlink uses the path without checking its identity again after the read. The third read retained the old inode. The new file disappeared and the helper reported eight bytes removed. Earlier changes fail verification and new names survive. Standalone and private payloads share this sequence. Direct proofs use a separate restore path.

[F-002][P2] src/codexspec/cleanup_runtime.py:1735 — Restoring a merged ref hides outstanding work in a moved checkout

After inspection, add a commit, rename the branch, move the checkout and restore the former feature ref at the delivered tip. The old cache approval still works and the recreated branch is offered for removal despite outstanding work. RC-002 — The registration check only runs for an absent ref. A restored ref supplies the previous tips without reconciling the original registration. Both registration spellings reproduced removal of a 520-byte cache under the old observation while one new commit survived. Without the recreated ref both actions were protected. Actual retirement and divergent tips have independent controls.

[F-003][P2] src/codexspec/cleanup_runtime.py:2288 — A submodule hides unrelated file changes

A readable checkout contains a tracked uninitialized submodule and independent local edits. The user receives no list of the staged, unstaged, untracked or ignored files. RC-003 — The ordinary index parser rejects mode 160000 and the committed tree parser rejects its commit entry before attaching the inventory. Git reported both README versions, notes and an ignored file. The helper reported only a submodule before and after staging gitlink removal. Ordinary conflict and pending merge controls list changes. Unsafe index reads stay prohibited.

[F-004][P2] src/codexspec/cleanup_runtime.py:2395 — A pending Git operation can hide a known checkout’s files

A native bisect detaches HEAD in the registered checkout with the original branch recorded in BISECT_START. The pending checkout is protected but the inventory omits every independently readable local change. RC-004 — The registration and administration checks require an attached branch and matching branch tip before considering operation ownership. Git identified the feature and both README versions, notes and ignored data. The helper returned conflicting checkout. A paused rebase uses the same attached-tip checks. Attached merges disclose changes. Unknown detached identity still warrants protection.

[F-005][P2] src/codexspec/cleanup_runtime.py:2511 — A rewritten anonymous address can falsely block cleanup

An anonymous branch remote literally names the selected checkout but Git rewrites it to the surviving primary. The agent cannot present verified independence because the helper issues an unconditional refusal. RC-005 — The raw address enters the direct dependency set before complex rewriting can be assessed. Git resolved the URL offline to the primary. The row stayed blocked exactly as with the direct reader. The unconfigured control allowed removal. Anonymous push overrides share the literal check. Named URLs use Git resolution.

#### Maintenance Suggestions

[M-001] src/codexspec/cleanup_runtime.py:941 — Narrow the manual release transition

The remaining release callers cannot hand off an active owner through the manual path. Limit the manual state change to retained work with evidence and preserve authenticated finish handling. This makes the actual transition and retry obligations explicit. The authenticated finish path records release first, standalone inspection refuses active owners and feature cleanup removes the directory directly. Preserve authenticated handoff, explicit hold release, retries, evidence retention and helper parity.

### Requirements Coverage

Complete. Assessed REQ-001 through REQ-006 and both nonfunctional requirements across S1–S13. DEC-002 permits the exact directory regardless of publication claims. Automatic handoff and standalone protection still apply. DEC-003 permits agent resolution of complex Git readers. The findings concern S4, S5, S7, S11 and S13.

Seven incoming checks were superseded by DEC-002. Five were verified, including ledger-only retry, nested Git protection and timing. FU-2-6 and FU-4-7 remain unresolved for discovery. FU-3-6 and FU-4-6 remain unresolved for moved registrations. FU-5-1 through FU-5-5 require independent verification of the five findings in order.

### Verification Summary

The feature resolver ran with `--feature` and the absolute feature directory in the selected worktree. It exited zero with stable status and content. The following checks ran in an isolated local copy with its own Git storage and dependencies. Each exited zero with unchanged project and copy fingerprints.

- `Python import location check`
- `.venv/bin/python -B internal/command_template_fragments.py --check-distribution`
- `.venv/bin/python -B -m internal.maintainer_doc_skills --check`
- `.venv/bin/ruff check --no-cache .`
- `.venv/bin/ruff format --check --no-cache .`
- `git --no-optional-locks diff --check`
- `.venv/bin/python -B -m pytest -q -p no:cacheprovider --tb=short -o tmp_path_retention_policy=failed tests/test_cleanup_delivery.py tests/test_cleanup_git.py tests/test_cleanup_workflow.py tests/test_cleanup_runtime.py tests/test_review_cache_merge_policy.py tests/test_feature_review_cache.py -k "delivery_requires or selection_rejects or renamed_and_moved or pending_merge or ignored_bare_repo or squash_approval or g1_ or g2_ or g3_ or local_dependency_assessment or manual_cache_scope or s9_conflict or manual_selection or partial_feature_removal or s15a_repository_helpers or standalone_use_prevents or lone_ledger or changed_feature_or_unsafe or delivered_scope or fresh_selection_at_same_path or preserve_ignored_material_and_deliver or c1_c4 or bind_result_validates or feature_selection_does_not_validate"`
- `Python additional.py`
- `Python restored.py`

The focused selection finished with 113 passed, 1247 deselected in 369.05s (0:06:09). The additional probe simulated concurrent publication, a gitlink, an active bisect and anonymous URL rewriting. The restored-ref probe used two Git registration names. Both completed and demonstrated the findings. The supplied pre-review baseline built both packages. The full suite passed 4,518 applicable cases after three script timeouts passed in isolation. The 102 existing skips were unchanged. Native Linux, Windows and PowerShell behavior was not exercised on this macOS host.

Four-worker matching tests on the same Mac passed all 2,051 original cases in 3,498.79 seconds and all 1,360 revised cases in 1,211.49 and 1,008.27 seconds. The 579 common installation checks took 1,748.97, 1,616.95 and 1,402.62 cumulative seconds. The earliest baseline had much lower contention. Both revised CPU totals also fell by about 69% against the repeated original. No actual push or publication was measured.

### Coverage Gaps

None.

<a id="review-round-6"></a>

## Round 6 — incremental review of 94831f516d16 (FAIL)

CodexSpec 0.7.36. See the [treatment](implementation.md#review-treatment-6)
and [verification](implementation.md#implementation-9) after the
[preceding round](#review-round-5).

### Verdict

**FAIL** — A changed Git destination can keep an obsolete approval, an interrupted walk loses readable names, and a local branch can be retired after its integration evidence changes.

### Scope

The default selector used /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1222-2048cw-simplify-cleanup on branch 2026-1222-2048cw-simplify-cleanup, with the matching feature explicitly selected. HEAD, origin/main and merge base were 735dafdcf5b848d79a78bcfec52e5eab29ab173a. No individual commit, parent or additional focus was selected. The incremental review since sha256:ea8b8548141ff92218df3ce1376098622ddb4ca380e6a926e70fbd53d49343cb used reviewer decisions. The complete feature fingerprint is sha256:94831f516d16a3d6df6e082cf53ccd5a3058f20b81a99da2e437b2d9b2bede76.

The 74 entries comprise zero committed, zero staged, 62 unstaged and 12 untracked changes. Reviewers examined 57 entries and verified 15 through their generators and checks. The codexspec-process-records-v1 projection withholds only `.codexspec/specs/2026-1222-2048cw-simplify-cleanup/implementation.md` and `.codexspec/specs/2026-1222-2048cw-simplify-cleanup/review-code.md` for separate archive validation. There were no uninspectable entries.

The 18 changed entries reach all four partitions through common discovery, approval, instructions and tests. No coverage was reused. An isolated primary and separate filesystem and command-execution specialists completed the five passes over selection and delivery, review lifecycle, local Git and follow-up commits, distribution and cost. They covered all five contracts.

Approval and destructive operations activated authorization, trust, paths, persistence and concurrency checks. Git arguments, configuration, revisions and hooks activated process, parsing and injection checks. Address resolution and the no-transfer rule activated provider and secret handling. Host commands, installed copies, public selectors and test responsibilities activated compatibility and build checks.

The index, common and change standards applied. All seven dimensions were completed. LOG and BUS traced current tips and delivery. SEC and CON traced private files and replacement during removal. ROB checked failed observations and retry. PER compared equivalent test groups. MAI verified the narrowed release transition. Python and shell standards covered file descriptors, exceptions, subprocess arguments and hook modes. Other listed languages and React have no affected implementation.

### Findings

[F-001][P1] src/codexspec/cleanup_runtime.py:2692 — A changed local Git destination can reuse obsolete evidence

An anonymous rewrite or file-backed remote points to a gitfile. After verification the file changes from the primary to the target registration. The old approval removes the checkout and registration needed by the reader. RC-001 — The recorded inputs include the definition but omit the effective local endpoint of these addresses. In two disposable repositories Git confirmed the new destination. Both snapshots and check IDs stayed unchanged, even on final verification. The same change to a named local URL invalidated the grant and retained the target.

[F-002][P2] src/codexspec/cleanup_runtime.py:2937 — An incomplete file walk drops the entire checkout list

One untracked file cannot be read, or the confirmed checkout includes a special file such as a FIFO. The protected row loses all known file names, including ordinary edits and ignored material. RC-002 — Content hashing and file validation can abort the walk itself before the classification fallback starts. README.md, notes and mine.local were visible in the control. Neither failed walk retained a list. The previous untracked walk did not hash these bytes. A locked index after successful discovery preserves the names. An unverified checkout correctly reveals none.

[F-003][P2] src/codexspec/cleanup_runtime.py:3085 — A branch-only squash approval can outlive its default tip

After the worktree is retired, another writer rewinds the default branch during the reader check for a squash-approved local branch. The approval deletes the feature branch although its work is no longer integrated. RC-003 — The abbreviated operations consume observations made before reader inspection. Deletion compares the feature OID alone and the workspace lock does not serialize ordinary Git writers. The feature was one commit ahead after rewind. Deletion succeeded. A new checkout during the same scan also lost its branch and a replacement record could be unlinked. The previous non-ancestor path required discard approval. Worktree and cache operations have separate final checks.

#### Maintenance Suggestions

None.

### Requirements Coverage

All six functional and both nonfunctional requirements were assessed across S1–S13. The defects concern S3, S7, S10, S11 and S13. DEC-002 permits the full delivered feature directory regardless of individual ownership claims. Standalone review evidence and automatic handoff have independent checks.

FU-3-6, FU-4-6 and FU-5-2 were verified for ordinary and suffixed registrations. FU-5-1, FU-5-3 and FU-5-4 were verified for concurrent replacement, gitlinks and identified detached operations. FU-2-6 and FU-4-7 remain open for an interrupted walk. FU-5-5 remains open for a changed effective endpoint. FU-6-1 to FU-6-3 cover the three findings in order. The earlier M-001 was verified. Active handoff is authenticated separately and releasing a hold preserves retained evidence.

### Verification Summary

The feature resolver ran with `--feature` and the absolute feature directory in the selected worktree. It exited zero with stable status and content. The following checks ran in an isolated local copy with its own Git storage and dependencies. Each exited zero with unchanged project and copy fingerprints.

- `Python import location check`
- `.venv/bin/python -B internal/command_template_fragments.py --check-distribution`
- `.venv/bin/python -B -m internal.maintainer_doc_skills --check`
- `.venv/bin/ruff check --no-cache .`
- `.venv/bin/ruff format --check --no-cache .`
- `git --no-optional-locks diff --check`
- `.venv/bin/python -B -m pytest -q -p no:cacheprovider -n 3 --dist worksteal --tb=short -o tmp_path_retention_policy=failed tests/test_cleanup_delivery.py tests/test_cleanup_git.py tests/test_cleanup_workflow.py tests/test_cleanup_runtime.py tests/test_review_cache_merge_policy.py tests/test_feature_review_cache.py -k "replaced_proof_survives or lone_ledger_replaced or restored_ref_does or gitlink_and_staged or detached_operation or unsafe_index_keeps or delivery_requires or selection_rejects or renamed_and_moved or pending_merge or ignored_bare_repo or squash_approval or g1_ or g2_ or g3_ or local_dependency_assessment or manual_cache_scope or s9_conflict or manual_selection or partial_feature_removal or s15a_repository_helpers or standalone_use_prevents or lone_ledger or changed_feature_or_unsafe or delivered_scope or fresh_selection_at_same_path or preserve_ignored_material_and_deliver or c1_c4 or bind_result_validates or feature_selection_does_not_validate"`
- `Python additional.py`
- `Python restored.py`
- `Python walk.py`
- `Python address.py`
- `Python during.py`
- `Python tip.py`

The focused selection finished with 127 passed in 54.31s. Disposable probes exercised post-read publication replacement, two restored refs, submodules, a bisect, file walk failures, effective Git addresses and late changes during reader inspection. The first rewind fixture had no parent. A real squash with a parent reproduced the branch loss. Both packages built. All 4,532 applicable cases passed without retries and 102 conditional skips remained. Native Windows, Linux and PowerShell remain outside the local macOS evidence.

The same four-worker selection on macOS ran 2,051 original cases in 3,498.79 seconds and 1,374 current cases in 1,203.04 seconds. The 579 common installation cases took 1,748.97 and 1,608.76 cumulative seconds. Child CPU time fell from 3,737.50 to 1,490.20 seconds. Earlier revised samples took 1,211.49 and 1,008.27 seconds before the fourteen additions. Load varied substantially across the runs. No commit, push, remote merge or release was timed.

### Coverage Gaps

None.

<a id="review-round-7"></a>

## Round 7 — incremental review of 66ff127c8317 (incomplete gate)

CodexSpec 0.7.36. See [treatment](implementation.md#review-treatment-7).

### Verdict

**Correction under the revised S3.** Withdraw F-001. A default rewind
cannot undo a merge of the current feature version. The same correction
applies to the rewind portion of round 6 F-003. See the
[decision and remaining checks](implementation.md#correction-after-round-7).
F-002 and F-003 remain open. The original assessment follows.

FAIL on two P1 findings and one P2. The implementation gate remains
INCONCLUSIVE because a required reviewer did not finish.

### Scope

Incremental from sha256:94831f516d16a3d6df6e082cf53ccd5a3058f20b81a99da2e437b2d9b2bede76 to
sha256:66ff127c8317ae760333841356ec5598e32c8ab7c3577ab9528ab7d13f78a1ae. Default selector on 2026-1222-2048cw-simplify-cleanup.
HEAD, origin/main and merge base are 735dafdcf5b848d79a78bcfec52e5eab29ab173a.
There are 62 unstaged and 12 untracked entries. No staged or committed
delta. The explicit feature directory supplied requirements. The
codexspec-process-records-v1 projection withheld only the current
feature's implementation.md and review-code.md. Both records count in
the 74 entries. The primary and filesystem reviewers covered local
delivery, inventory, Git consumers, cache callers, distribution and
tests. Command execution review was interrupted.

### Findings

- **F-001 (P1)**. `src/codexspec/cleanup_runtime.py:2909`. The default branch moves behind the feature while the final dependency scan runs. Approval deletes the local branch even though the feature is now ahead. RC-001. Tip validation precedes the final reader scan. Only the feature tip is compared on deletion. late.log reproduced deletion of a branch one commit ahead after a squash rewind. Earlier rewinds and a new checkout were blocked.
- **F-002 (P1)**. `src/codexspec/cleanup_runtime.py:2622`. Git opens publisher.git for the local address publisher. Its pointer changes from the primary to a linked registration. The earlier approval can remove the checkout used by a local Git reader. RC-002. The address observation ends at a missing literal path. suffix.log reproduced identical snapshots and dependency IDs for rewritten, file-defined and named addresses. Exact paths invalidated the old approval.
- **F-003 (P2)**. `src/codexspec/cleanup_runtime.py:475`. A directory inside a verified checkout is a mount point. The helper keeps the checkout but omits safely discovered siblings. RC-003. Boundary rejection exits the walk before the caller preserves the file inventory. boundary.log modeled a nested mount. The same checkout otherwise listed README.md, notes and mine.local. Regular unreadable files, directories and FIFOs retained names.

#### Maintenance Suggestions

None separately identified.

### Requirements Coverage

Partial. FU-2-6, FU-4-7 and FU-5-5 passed their original controls.
FU-6-1 through FU-6-3 remain open for the variants above. The earlier
successful checks alone cannot close the obligations.

### Verification Summary

The coordinator built both archives with uv build. The serial reliability
modules passed 12 tests and the five-worker run passed 4,528 with 102
conditional skips. Ruff lint and format, git diff --check, the maintainer
skill check and the distribution check passed. The independent reviewers
traced the installed copies and checked disposable repositories. The
coordinator verified the late rewind, Git suffix and simulated nested
mount in disposable fixtures. No actual project cleanup was attempted.

### Coverage Gaps

G-001 blocks acceptance. The command specialist stopped at a platform
safety boundary. Preliminary observations about URL-less remotes and
parent path components were not independently verified. Keep them as
open questions. The next gate must establish command coverage independently.

<a id="review-round-8"></a>

## Round 8 — complete review of c2d0f420fa7a (FAIL)

CodexSpec 0.7.36. See [treatment](implementation.md#review-treatment-8).

### Verdict

FAIL. One P2 finding remains. The merge history checks follow revised S3.

### Scope

Complete review of sha256:c2d0f420fa7a91d8d89459d4837fe0aebee72f535c9ac85006424c5fcfed71ff on 2026-1222-2048cw-simplify-cleanup.
The revised merge requirement and the incomplete attempt required fresh
coverage. Default selection against origin/main, with HEAD, base and
merge base at 735dafdcf5b848d79a78bcfec52e5eab29ab173a. The explicit feature directory
provided requirements. Of 74 entries, 62 were unstaged and 12 untracked.
The codexspec-process-records-v1 projection withheld only implementation.md
and review-code.md in this feature. All other entries were reviewed.
The isolated primary and both specialists completed the review, including
filesystem handling and command execution.

### Findings

- **F-001 (P2)**. `src/codexspec/cleanup_runtime.py:3041`. A checkout
  containing two independent repositories and an ordinary file exposes
  only the ordinary file in the classified list. The refusal names one
  repository. A lock or bisect can hide both. RC-001 is the omission of
  discovered boundary names on the classification success path. With an
  index lock the fallback lists both roots. No removal occurred.

#### Maintenance Suggestions

None.

### Requirements Coverage

S1–S13 were reviewed. FU-2-6 and FU-4-7 remain unresolved for F-001.
FU-5-5, FU-6-1 and FU-6-2 passed the address, suffix and incomplete
inventory checks. FU-6-3 follows revised NEED-003. Default branch changes
alone preserve merge evidence while new feature commits require new proof.

### Verification Summary

The coordinator built both archives, ran the serial and parallel suites,
then corrected two obsolete test expectations and reran all 13 affected
variants. The combined results cover 4,544 passing cases and 102 conditional
skips. Ruff lint and format, Git whitespace, Markdown lint, translation
structure, maintainer generation, distribution and installed helper checks
passed. The primary and coordinator separately reproduced F-001 in
disposable repositories. Both specialists traced the relevant paths
statically. Native Linux, Windows and PowerShell were outside this local run.

### Coverage Gaps

No separate blocking evidence gap. FU-8-1 requires verification that
every safely discovered nested root remains visible without traversal.

<a id="review-round-9"></a>

## Round 9 — incremental review of c57dffdb8608 (FAIL)

CodexSpec 0.7.36. See [treatment](implementation.md#review-treatment-9).

### Verdict

FAIL. One P2 finding. The three incoming root disclosure checks passed.

### Scope

Incremental review of sha256:c57dffdb8608cf4389fcac8df78a29b69e3041fcd29ec8546a2d572ef224ab3c from sha256:c2d0f420fa7a91d8d89459d4837fe0aebee72f535c9ac85006424c5fcfed71ff.
Default selector, feature 2026-1222-2048cw-simplify-cleanup, base origin/main, HEAD and merge
base 735dafdcf5b848d79a78bcfec52e5eab29ab173a. Of 74 entries, 62 were unstaged
and 12 untracked. Only the two current process records were withheld under
codexspec-process-records-v1. The isolated primary and joint filesystem
and command specialist traced discovery, classification, preservation,
installation, instructions and tests. Unchanged delivery, cache, timing
and commit behavior retain the independent coverage of round 8.

### Findings

- **F-001 (P2)**. `src/codexspec/cleanup_runtime.py:2468` enumerates
  ignored files inside nested bare repositories. The ignored archive
  test at test_cleanup_delivery.py:292 expects an internal HEAD. RC-001
  is the loss of boundaries between enumeration and Git classification.
  The line-ending query can read tracked descendants too. The helper
  still prevents deletion. Index-only queries and fallback names are safe.

#### Maintenance Suggestions

None.

### Requirements Coverage

S7 now returns both roots in normal, locked, busy and index-lock cases.
FU-2-6, FU-4-7 and FU-8-1 passed. FU-9-1 covers the separate contents issue.

### Verification Summary

The coordinator reproduced the missing field and ran 43 passing focused
checks after the change. The distribution and maintainer checks, Ruff,
Git whitespace and both archive builds passed. Twelve serial and 4,533
parallel tests passed with 102 conditional skips. Both reviewers traced
the stale test expectation statically.

### Coverage Gaps

No separate blocking gap. The implementation requires correction.

<a id="review-round-10"></a>

## Round 10 — incremental review of b53b60ca39dd (FAIL)

CodexSpec 0.7.36. See [treatment](implementation.md#review-treatment-10).

### Verdict

FAIL. One P2 finding.

### Scope

Incremental from sha256:c57dffdb8608cf4389fcac8df78a29b69e3041fcd29ec8546a2d572ef224ab3c to sha256:b53b60ca39dd272c3a1c37b5acffcd814aef1218f46c1ce3d4f9b7c6086793df. Default selector,
feature 2026-1222-2048cw-simplify-cleanup, origin/main, base and HEAD 735dafdcf5b848d79a78bcfec52e5eab29ab173a.
The 74 entries include 62 unstaged and 12 untracked changes. Only the
two process records were withheld under codexspec-process-records-v1.
The primary and combined filesystem and Git specialist reviewed outer
classification, helper copies, delivery tests and consumers. Unchanged
delivery and cache decisions retain their earlier coverage.

### Findings

- **F-001 (P2)**. `src/codexspec/cleanup_runtime.py:2468` compares names
  of opaque roots lexically. RC-001. The specialist identified a false
  deletion for a case-only rename. The coordinator confirmed that archive
  and Archive denoted the same directory on macOS. The helper reported
  archive/tracked as unstaged despite not reading that directory.
  Removal remained blocked. Exact spelling and bare repository controls
  passed. The primary reported no other finding.

#### Maintenance Suggestions

None.

### Requirements Coverage

The three discovery checks FU-2-6, FU-4-7 and FU-8-1 passed. The round 9
machine handoff kept these checks open despite the positive human
assessment. All three were evaluated again. FU-9-1 remains open
for the directory alias variant.

### Verification Summary

336 Git, delivery and instruction tests and 18 package tests passed.
Build, Ruff, whitespace, distribution and maintainer checks passed.
The isolated reviews were static. The coordinator used a disposable
repository for the alias control. No project files were removed.

### Coverage Gaps

No additional gap. FU-10-1 requires a volume-aware comparison.

<a id="review-round-11"></a>

## Round 11 — incremental review of d4a4fb334dcb (FAIL)

CodexSpec 0.7.36. See [treatment](implementation.md#review-treatment-11).

### Verdict

FAIL. One P2 finding.

### Scope

Incremental from sha256:b53b60ca39dd272c3a1c37b5acffcd814aef1218f46c1ce3d4f9b7c6086793df to sha256:d4a4fb334dcbaaefd9e448fabb20b6b5682b551697aeb3925fc3578c431d86ca on 2026-1222-2048cw-simplify-cleanup.
Default selector, origin/main, HEAD and merge base 735dafdcf5b848d79a78bcfec52e5eab29ab173a.
Of 74 entries, 62 were unstaged and 12 untracked. Withheld only the two
current process records under codexspec-process-records-v1. The primary
and joint filesystem and Git specialist traced the directory identity
check, classification, delivery tests and installed copies. Other
unchanged areas retain prior coverage.

### Findings

- **F-001 (P2)**. `src/codexspec/cleanup_runtime.py:2468`. A tracked directory is
  replaced by an ordinary file beside an independent repository.
  RC-001. The parent check requires every existing component to be a directory even when a file establishes the outer deletion. leaf.log shows Git reports a deletion, a replacement and a README edit while the helper returns only names. The case alias control passed. The helper
  refused removal.

#### Maintenance Suggestions

None.

### Requirements Coverage

FU-9-1 passed. FU-10-1 remains open for a genuine outer deletion.

### Verification Summary

The static reviewers independently reported the same issue. The coordinator
reproduced it in a disposable repository. Build, 354 affected and package
tests, Ruff, whitespace, installed copies and distribution checks passed.

### Coverage Gaps

No separate gap. FU-11-1 requires the replacement control.

<a id="review-round-12"></a>

## Round 12 — incremental review of 694fc7d18249 (PASS)

CodexSpec 0.7.36. See [treatment](implementation.md#review-treatment-12).

### Verdict

PASS for the incremental scope. Complete review is still required.

### Scope

Incremental from sha256:d4a4fb334dcbaaefd9e448fabb20b6b5682b551697aeb3925fc3578c431d86ca to sha256:694fc7d18249b9c18eee8844ea2c4902b740dfd4a15651130191f3c6ecf7aeba on 2026-1222-2048cw-simplify-cleanup.
Default selector, origin/main, HEAD and merge base 735dafdcf5b848d79a78bcfec52e5eab29ab173a.
Of 74 entries, 62 were unstaged and 12 untracked. Only the current
implementation and code review records were withheld under
codexspec-process-records-v1. The isolated primary and joint filesystem
and Git specialist reviewed parent traversal in file_changes, both
installed copies, the manifest and delivery tests. Unchanged cache,
delivery and commit decisions retain their earlier independent coverage.

### Findings

None.

#### Maintenance Suggestions

None.

### Requirements Coverage

S7, DEC-001 and NEED-005. Both follow-ups passed. FU-10-1 distinguishes
case aliases from genuine deletions. FU-11-1 preserves the three outer
change classifications and the independent vendor root.

### Verification Summary

Both reviewers traced the affected paths statically. The coordinator
observed the failing replacement test, then verified 355 affected cases,
including packaging. Both archives built. Ruff, whitespace, maintainer
and distribution checks passed. The preceding full baseline passed 4,545
cases with 102 conditional skips before the classification refinements.

### Coverage Gaps

None for the incremental scope.

<a id="review-round-13"></a>

## Round 13 — complete review of 694fc7d18249 (FAIL)

CodexSpec 0.7.36. See [treatment](implementation.md#review-treatment-13).

### Verdict

FAIL. One P2 finding.

### Scope

Complete review of sha256:694fc7d18249b9c18eee8844ea2c4902b740dfd4a15651130191f3c6ecf7aeba, default selector at 2026-1222-2048cw-simplify-cleanup.
HEAD, origin/main and merge base 735dafdcf5b848d79a78bcfec52e5eab29ab173a.
Of 74 entries, 62 were unstaged and 12 untracked. Only the two current
process records were withheld under codexspec-process-records-v1. The
isolated primary and filesystem and command specialists examined S1–S13.

### Findings

- **F-001 (P2)**. `src/codexspec/cleanup_runtime.py:1806`. A feature with
  a verified workspace and a merged product commit can lack both workflow
  files. RC-001. The helper equates a workflow document at a fixed path with the identity of the delivered feature. This prevents cache and workspace cleanup even
  after explicit confirmation. The same check appears at retirement.
  The primary and command specialist independently identified this issue.
  The filesystem specialist reported no additional finding.

#### Maintenance Suggestions

None.

### Requirements Coverage

The direct review case under S3 conflicts with the fixed document check.
Other controls covered delivery, local inventory, handoff, dependencies,
commit delegation, installations, documentation and test costs.

### Verification Summary

The coordinator reproduced F-001 with an ordinary local fast-forward,
then supplied explicit confirmation. Both inventories remained blocked.
The 355 affected cases, package builds, generation, Ruff and whitespace
checks passed. The prior full baseline preceded classification changes.
The isolated reviewers performed static checks.

### Coverage Gaps

No separate gap. FU-13-1 requires a product-only feature control.

<a id="review-round-14"></a>

## Round 14 — incremental review of 81b96f2d63b0 (FAIL)

CodexSpec 0.7.36. See [treatment](implementation.md#review-treatment-14).

### Verdict

FAIL. FU-13-1 remains open for the cache-last order.

### Scope

Incremental from sha256:694fc7d18249b9c18eee8844ea2c4902b740dfd4a15651130191f3c6ecf7aeba to sha256:81b96f2d63b09bdf936b731e3f01ae24f3703d99ed10c522a72857bdd5e6729e.
Default selector on 2026-1222-2048cw-simplify-cleanup, origin/main and HEAD at 735dafdcf5b848d79a78bcfec52e5eab29ab173a.
74 entries, 62 unstaged and 12 untracked. Only the two process records
were withheld under codexspec-process-records-v1.

### Findings

- **F-001 (P2)**. RC-001. At `src/codexspec/cleanup_runtime.py:1803`
  the same verified assessment stops working after workspace retirement
  because identification depends on the removed record. The primary
  reviewer found this order. The joint specialist verified cache first.

#### Maintenance Suggestions

None.

### Requirements Coverage

S3 and independent component selection require both orders. Starting
points, unmerged changes and cache-first cleanup passed.

### Verification Summary

The coordinator reversed the order in a disposable copy of the regression
and reproduced a missing cache operation. The preceding 399 tests passed.
Both installed helpers match source.

### Coverage Gaps

None for the incremental scope.

<a id="review-round-15"></a>

## Round 15 — incremental review of 296050129540 (PASS)

CodexSpec 0.7.36. See [treatment](implementation.md#review-treatment-15).

### Verdict

PASS for the incremental scope. Complete review follows separately.

### Scope

Incremental from sha256:81b96f2d63b09bdf936b731e3f01ae24f3703d99ed10c522a72857bdd5e6729e to sha256:2960501295405da78280e50ec2f453310df332778f13024bae256af62931dcbf.
Default selector on 2026-1222-2048cw-simplify-cleanup, origin/main and HEAD at 735dafdcf5b848d79a78bcfec52e5eab29ab173a.
74 entries, 62 unstaged and 12 untracked. Only the two process records
were withheld under codexspec-process-records-v1. The affected paths
include the helper, both host copies, installation manifest and tests.

### Findings

None.

#### Maintenance Suggestions

None.

### Requirements Coverage

FU-13-1 verified. A ready workspace identifies a direct feature past its
starting point. After the branch, checkout and record have been removed,
the exact merge assessment can still support independent cache cleanup.
Absence alone does not authorize it. A changed live branch needs fresh
merge evidence. These controls cover S3, S4 and independent selection.

### Verification Summary

The primary reviewer and the joint Git and filesystem specialist traced
both removal orders. The coordinator verified both with real temporary
repositories. Of 400 selected cases, 396 passed initially. Four package
checks skipped until supplied the fresh archives, then passed. Both
packages built. Ruff, whitespace and generation checks passed.

### Coverage Gaps

None for this increment.

<a id="review-round-16"></a>

## Round 16 — complete review of 296050129540 (PASS)

CodexSpec 0.7.36. See [treatment](implementation.md#review-treatment-16).

### Verdict

PASS. No P0–P3 findings, open follow-ups or pending maintenance.

### Scope

Complete default review of sha256:2960501295405da78280e50ec2f453310df332778f13024bae256af62931dcbf on 2026-1222-2048cw-simplify-cleanup.
HEAD, origin/main and merge base 735dafdcf5b848d79a78bcfec52e5eab29ab173a. Of 74 entries, 62 were unstaged
and 12 untracked. Only the current implementation and review records were
withheld under codexspec-process-records-v1. The isolated primary and
joint filesystem and command specialist reviewed the full selection
independently. No previous conclusions were supplied.

### Findings

None.

#### Maintenance Suggestions

None.

### Requirements Coverage

- S1–S4. FeatureIntegration serves both inventories. A historical assessment
  applies to the merged version across default movement and retirement.
  Starting points and new unmerged commits remain protected.
- S5–S6. The exact directory, renewed snapshot, standalone decisions and
  handoff are separate from permission to reuse evidence.
- S7–S8 and S13. File discovery precedes Git classification. Both reviewers
  traced independent roots, recovery material and local dependency checks.
  The specialist also checked aliases, mounts and partial removal.
- S9–S11. Review covered separate commit dispatch, hook execution, original
  index validation, ordered reinspection, retry and local removal.
- S12. The primary examined test responsibilities, shared fragments,
  commands, installation and eight languages. The coordinator supplied
  matched timing and verified builds and distribution.

### Verification Summary

The isolated reviews were static. Both helper pairs match the maintained
sources. Before the direct-review changes, 4,547 tests passed and 102
were skipped. On this version, 396 selected tests passed and the four
package checks passed with the fresh archives. Ruff, whitespace, command
generation, maintainer checks and Markdown passed. The earlier matched
1,374-case selection took 1,203.04 seconds, 65.6% less than the repeated
base. This comparison does not measure the final build or the full suite.

### Coverage Gaps

No blocking gap. Runtime evidence is local to macOS. Native Windows,
Linux and PowerShell execution was unavailable.
