# Review caches by feature

- **Feature ID**: `2026-1220-1054uv`
- **Status**: Confirmed
- **Last confirmed**: 2026-12-20

Only confirmed entries govern downstream work. Superseded rules remain here
to explain the decisions they once supported.

## Problem

After a feature branch merges, a maintainer can use `cleanup` to find and
remove all of that feature’s review cache in one authorized operation, even
after deleting the branch and worktree. Other features can keep running.

During local cleanup of [PR #98](https://github.com/Zts0hg/codexspec/pull/98),
the feature filter returned two results before worktree removal and none
afterwards. Both results and the loop ledger were still on disk. Their
fingerprints matched the [two recorded reviews](../2026-1219-2119e6-review-coverage-and-records/review-code.md).
At baseline `4b5c33fa`, the [cleanup helper](../../../src/codexspec/cleanup_runtime.py)
checks the original absolute path in each manifest against live Git worktrees.
When that check fails, the feature filter loses the association. A separate
repository-wide activity check can block deletion even while the association
is known.

A **result** contains the report and supporting evidence for reviewed content.
Its **fingerprint** identifies that content. A **round** is one review run with
its own ID, report, supporting evidence and temporary workspace.
The **loop ledger** records the sequence of rounds, decisions and unfinished
work that a caller needs to resume a review.

## Command responsibilities

- `review-code` saves each round’s report and evidence under its feature.
- `implement-tasks` keeps the feature’s ledger with those rounds and tracks
  unfinished work for that feature.
- `cleanup` identifies which feature branch owns each cache item, checks
  whether the branch merged and presents the items for authorized removal.
  It does not run a review or assess what the report says.

## Needs

### NEED-001 — Query review caches by feature with `cleanup`

- **Status**: confirmed
- **Statement**: `cleanup` must show attributable results, temporary rounds and
  the ledger together in both the repository inventory and the exact
  `cleanup --feature <full-feature-name>` selection. Removing the originating worktree, branch
  or registration must leave historical results discoverable. Show each
  item’s location, size, associated feature branch, evidence of ownership,
  merge status and any reason to keep it. Distinguish a verified merge from
  a missing branch or worktree.
- **Boundary**: Evaluate association and deletion separately. A result may
  belong in the feature inventory while deletion remains unavailable. Explain
  missing evidence and conflicting claims. Leave items that cannot be attributed
  in the repository inventory and outside any specific feature selection.
  With no feature filter, list the repository’s full inventory and show
  unattributed entries separately.

### NEED-002 — Clean up a merged feature independently

- **Status**: confirmed
- **Statement**: Once a feature branch has merged, `cleanup` offers its entire review
  cache for cleanup, including every round’s reports, evidence, logs,
  remaining temporary copies and ledger. Another feature’s development or
  review does not require this cache to be kept.
- **Feature rule**: A verified merge establishes delivery for cleanup.
  Offer all attributable cache items regardless of active flags, holds,
  unfinished work, ledger closure or use by another review. Do not search
  for consumers or compare contents across reviews. Do not require workflow
  documents for a direct review. An unmerged or unverified feature stays
  visible without a cache removal action. Keep objects of uncertain ownership
  and unrelated files outside the proposal.
- **Standalone rule**: Reviews that never resolved a feature remain separate.
  Show them only without a feature filter. Keep running, held and uncertain
  work protected. Offer completed, unused evidence for explicit selection.
  Standalone activity cannot suppress a merged feature. Removing a branch
  does not convert its attributable results into standalone reviews.

### NEED-003 — Authorize a concrete selection and verify each removal

- **Status**: confirmed
- **Statement**: `cleanup` starts with a read-only inventory. Show the exact items,
  risks and estimated reclaimable space. Explain that deleting review
  evidence can require a fresh complete review. Allow one explicit approval
  for all eligible items or a named subset. A merge never triggers deletion
  by itself. Approval for one location never extends to another.
- **Execution**: Before each removal, verify that the selected item is still
  the one approved and confirm its ownership, merge evidence for a feature
  and exact authorization. For standalone items recheck use. Stop affected
  steps if evidence changes. Process selected results before the selected
  ledger. Remove only directories verified empty at the end. Preserve
  unselected and unknown files. Report removed, retained and failed items,
  verified size changes and remaining work.

## Decisions

### DEC-001 — Group new cache entries by the full feature directory name

- **Status**: confirmed
- **Decision**: Keep the shared repository cache outside all checkouts.
  For each feature, create one cache directory with exactly the same name
  as its directory under `.codexspec/specs/`, including the timestamp and slug.
  Store each review directly under `rounds/<round-id>/` in that feature’s
  directory. Record the code fingerprint only in the review records and
  ledger. Never use it as a directory name in the new layout.

The following layout applies to `review-code`, `implement-tasks` and `cleanup`
relative to the repository’s cache root.

```text
features/<full-feature-name>/
  rounds/<round-id>/
    report.md
    envelope.json
    work/
  loop.json
standalone/
```

A direct review with a resolved feature belongs in that feature’s directory.
Reserve `standalone/` for reviews without an associated feature.

`review-code` keeps each round’s report, machine records and evidence together.
`implement-tasks` records the round ID, verdict and remaining work in `loop.json`.
Only its private `work/` directory is disposable at handoff. When two reviews
cover the same code, keep both round directories, verdicts and outstanding
checks. Use the round ID to select the exact review and the fingerprint to
check the reviewed content. If a baseline is ambiguous, require fresh
complete coverage.

- **Reason**: A stable feature name keeps related data together across worktree
  removal. Grouping all results by fingerprint alone forced cleanup to
  reconstruct the feature from a checkout that could already be gone.

### DEC-002 — Read older caches in place

- **Status**: confirmed
- **Decision**: Existing `results/`, `rounds/` and `loops/` entries stay at
  their original locations. Use older caches only for inspection and cleanup.
  `cleanup` lists attributable old and new entries together. It requires
  no special upgrade before inspecting the existing data.
- **Older ledgers**: Identify the branch that owns the ledger. A verified
  merge and ownership are sufficient to offer it. Ignore missing or stale
  completion fields, outstanding queues and reservations for this decision.
  Historical data stays in place. Protect ambiguous ownership separately.
- **Review continuity**: Within one feature, `review-code` and
  `implement-tasks` can use that feature’s own compatible rounds. New features use the repository’s code, tests and
  formal project documents for context, without depending on any earlier
  feature’s review cache. If CodexSpec is upgraded during unfinished work,
  `implement-tasks` identifies and rechecks unresolved issues. `review-code`
  performs a fresh complete review from the code and formal documents.
  Neither command relies on the old runtime cache.
- **Compatibility**: This changes the location of new results specified in
  the [earlier cleanup requirements](../2026-1214-0053m7-feature-cleanup/requirements.md).
  Existing data needs no migration.

### DEC-003 — Base cleanup on branch ownership and merge status

- **Status**: confirmed
- **Decision**: Each `review-code` round saves its own report and evidence.
  For example, an initial review and another after repairs leave two rounds.
  `cleanup` lists every round for the selected feature branch together.
  Eligibility follows NEED-002 and NEED-003. Do not compare report text,
  supporting evidence, review verdicts, reviewed code versions or fingerprints
  across results to decide which to retain. Two different reports for the
  same code are both eligible once their branch has merged.
- **Boundary**: Ownership and merge checks may use repository and branch
  metadata. Checking that an approved item has not changed before removal
  protects the user’s selection. Neither check requires comparing reviews.

## Constraints

### CON-001 — Verify ownership independently of a live worktree

- **Status**: confirmed
- **Statement**: New results must preserve evidence of repository and feature
  ownership that remains verifiable after worktree removal. For either layout,
  `cleanup` independently verifies ownership, merge status for feature branches,
  use for standalone reviews and explicit authorization before deletion. A matching name, path, commit or fingerprint alone is insufficient.
  Protect against foreign copies, redirected paths, replaced repositories and
  stale approvals. See the [repository path reuse evidence](../../profile/pitfalls/P-2026-1214-0053m7-12-repository-path-reuse-can-replay-approvals.md).

### CON-002 — Keep formal records independent

- **Status**: confirmed
- **Statement**: `review-code` and `implement-tasks` preserve
  [self-contained formal review and implementation records](../2026-1219-2119e6-review-coverage-and-records/requirements.md).
  `cleanup` must work without cache links in those documents. A recorded
  fingerprint identifies reviewed content and creates no retention obligation
  by itself. Deleting a cache must leave the authored records intact.

### CON-003 — Cover the lifecycle with regression tests

- **Status**: confirmed
- **Statement**: Verify the following outcomes across the affected commands.

| Scenario | Expected outcome |
| --- | --- |
| `review-code` runs again on unchanged code | Both reports survive in separate rounds. `implement-tasks` connects each with its own ledger entry. |
| A feature worktree and branch disappear | The exact feature filter still finds its results. Insufficient deletion evidence is visible. |
| Historical regression for PR #98 after worktree and branch removal | `cleanup --feature 2026-1219-2119e6-review-coverage-and-records` finds two reports and one ledger. With merge and ownership verified, one approval can clear all three despite the missing completion field. Other features use their actual item counts. |
| A merged feature has different reports across layouts or rounds | List all its items without comparing report contents or code versions. |
| Another feature is active or has identical content | Its state and records have no effect on the merged feature. |
| CodexSpec changes versions during development | Review the code and formal records afresh, recheck unfinished issues and leave older caches available for inspection and cleanup. |
| A review has no feature | List it separately. Keep ongoing, held or uncertain reviews protected and offer completed idle results for explicit approval. |
| A feature has active, held, pending or incomplete records | Offer its attributable cache after a verified merge. Retain the entire feature cache when the merge is unverified. |
| A merged feature has only direct reviews | Offer attributable results without requiring the workflow's delivery documents or ledger. |
| A selection is partial or complete | Remove only approved items, process the ledger last and preserve nonempty directories. |
| Ownership, merge evidence or approved contents change | Pause affected removals and report the surviving state. Recheck use separately for standalone reviews. |

## Out of scope

### OUT-001 — No bulk migration or blanket deletion

- **Status**: confirmed
- **Statement**: Do not relocate old caches automatically, rewrite historical
  feature documents or authorize recursive deletion of a feature directory.
  Limit changes to review cache behavior in `review-code`, `implement-tasks`
  and `cleanup`. Keep review acceptance standards, branch integration,
  worktree and remote permissions unchanged.

## Open questions

None. OPEN-001 is resolved.

## Resolved questions

### OPEN-001 — Protect active reviews when cleanup versions differ

- **Status**: resolved by [DEC-002](#dec-002--read-older-caches-in-place).
- **Evidence**: The [round 2 reproduction](review-code.md#r2-f-009)
  explicitly registered another feature as a consumer of an older result.
  The old helper did not see that registration. The test did not establish
  that an actual new feature needed or read the old report.
- **Resolution**: The usual workflow upgrades CodexSpec after merge. If an
  upgrade occurs earlier, use a fresh complete review. A new review has no
  dependency on older cache entries.

## Superseded entries

### Original result directory in DEC-001

- **Status**: superseded
- **Former rule**: New reports used a fingerprint directory within each
  feature, with a separate temporary directory per round.
- **Replacement**: [DEC-001](#dec-001--group-new-cache-entries-by-the-full-feature-directory-name)
  groups reports and evidence by round. DEC-002 preserves existing caches.

### Upgrade prerequisite previously added to DEC-002

- **Status**: superseded
- **Former rule**: Each checkout running cleanup had to upgrade its command and
  helper before using a shared cache with newer reviews. The rule also excluded
  compatibility markers in the older layout.
- **Replacement**: The maintainer withdrew both constraints. [OPEN-001](#open-001--protect-active-reviews-when-cleanup-versions-differ)
  records the decision for reviews that span an upgrade.

### Earlier cross-feature use assumption in NEED-002

- **Status**: superseded
- **Former rule**: The protection rule allowed for one feature’s review to
  use and temporarily protect another feature’s cached results.
- **Replacement**: [NEED-002](#need-002--clean-up-a-merged-feature-independently)
  separates standalone use checks from feature cleanup. DEC-002 limits review reuse to the same feature.

### Earlier comparison rule in DEC-003

- **Status**: superseded
- **Former rule**: Compare reports with matching fingerprints across layouts
  and retain both if they differ or cannot be compared.
- **Replacement**: [DEC-003](#dec-003--base-cleanup-on-branch-ownership-and-merge-status)
  removes report comparison from cleanup decisions.

### Earlier occupancy checks for merged features

- **Status**: superseded
- **Former rule**: Check reservations, consumers, holds, delivery documents
  and unfinished queues before deleting a merged feature’s results or ledger.
- **Replacement**: The maintainer clarified that a verified merge completes
  the feature. A stale ledger cannot override it. The previous cleanup
  requirement for activity protection still governs standalone reviews.

## Confirmation log

### 2026-12-20 — Feature cache organization and cleanup

- **Summary presented**: Group new reviews by full feature name, read older
  data in place, keep attribution separate from permission to delete, protect
  actual consumers, compare duplicate locations and verify each authorized
  cleanup step, including completed ledgers.
- **User confirmation**: The maintainer selected the feature layout, legacy
  compatibility, activity scope and ledger rules, accepted the duplicate
  policy and requested the confirmed requirements for review.
- **Entries confirmed**: NEED-001 through NEED-003, DEC-001 through DEC-003,
  CON-001 through CON-003 and OUT-001.

### 2026-12-20 — One directory per review round

- **User confirmation**: “是，按功能和轮次存放，指纹只保留在记录中，继续修复和验证。”
- **Entries updated**: DEC-001 and DEC-003. Each review has a separate round
  directory under the exact feature directory name, even for identical code.

### 2026-12-20 — Restore the reviewed requirements

- **User confirmation**: “备份现状，从原始需求恢复，保留按轮次存放，撤回升级约束。只做到需求审阅”
- **Effect**: Restore the original DEC-002. The earlier message “先升级cleanup”
  no longer establishes a version prerequisite or a restriction on compatibility
  markers. Keep DEC-001 and DEC-003 as revised for per-round storage.
- **Open at that stage**: OPEN-001. The following decision resolves it.

### 2026-12-20 — Separate feature reviews from cleanup

- **User confirmation**: “新版从仓库代码和正式文档重新做完整评审，重新核对未解决事项。旧缓存只供查看和清理”
- **User confirmation**: “可以。这些证据足够就允许清理，归属或占用仍有疑问的项目单独保留”
- **Cleanup scope**: The maintainer specified that cleanup identifies the
  associated branches, checks whether they merged and offers all of a merged
  feature’s review cache for removal. Report content and reviewed versions
  do not determine retention.
- **Entries updated**: NEED-001 through NEED-003, DEC-002, DEC-003 and
  CON-003. OPEN-001 is resolved. The requested scope ends at requirements
  review.

### 2026-12-20 — Final requirements approval

- **Summary presented**: Identify each command’s responsibility. Keep general
  inventory rules independent of example counts. Use PR #98 as a regression
  case. Select merged caches without comparing report content or versions.
- **User confirmation**: “确认，按这版更新 requirements.md，按照auto next自动推进”
- **Entries confirmed**: NEED-001, NEED-002, NEED-003, DEC-001, DEC-002,
  DEC-003, CON-001, CON-002, CON-003 and OUT-001. No open issue remains.
  This authorization replaces the earlier pause at requirements review.

### 2026-12-20 — Merge is the feature cleanup boundary

- **User clarification**: “特性分支已经合并之后评审缓存都可以删除。”
- **User approval**: “按已合并特性可清理、无关联评审单独处理的规则，更新需求并继续自动实现和复审”
- **Effect**: This revises NEED-002, NEED-003, DEC-002, DEC-003, CON-001 and
  CON-003. The maintainer rejected the premise that cleanup must infer
  ongoing use of a merged feature. Keep attribution, integration and exact
  grants. Preserve the existing use checks for independent reviews only.
  Continue automatic implementation and independent review.
