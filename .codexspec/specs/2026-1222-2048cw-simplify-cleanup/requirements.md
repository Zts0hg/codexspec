# Local cleanup after feature delivery

**Feature ID**: `2026-1222-2048cw`
**Status**: Confirmed
**Last confirmed**: 2026-12-23

Only confirmed entries govern downstream work. This feature defines how
CodexSpec serves developers. It grants no authority to clean a real project.

## Motivation

Ideally a developer who started with a clean project finishes with just the
delivered updates on the default branch. A developer may also choose to keep
local files. A clean Git status can conceal both disposable build output and
the only copy of a personal file.

At `735dafd`, a read-only inspection of a merged worktree found 2,652 ignored
files including a local backup absent from the default checkout. In the shared
cache the same feature had 14 round directories with reports. All 14 directory
numbers matched their recorded values, but the device number had changed.
The exact feature query returned no results. These observations explain the
need for complete inventories and stable directory selection. They set no size or
count thresholds.

## Needs

### NEED-001 — Finish local development work

- **Status**: confirmed
- **Statement**: Keep `cleanup` for user-initiated local cleanup after delivery.
  For a fully selected, delivered ordinary feature, remove its review cache,
  worktree, Git registration, local feature branch and CodexSpec workspace
  record. Finish any remaining components if others have already gone.
  Preserve the delivered work and the files the user elects to keep. The
  normal result has no other feature residue.

### NEED-002 — Offer a single understandable selection

- **Status**: confirmed
- **Statement**: Start with a read-only inventory of this repository grouped by
  feature. Explain delivery evidence, items, proposed dispositions, risks and
  estimated space savings. Recommend all verified merged ordinary features.
  Allow one explicit approval for all or a subset. Preserve `--feature` with
  the exact full feature name, `--cache` for review data alone and `--branches`
  for local branch and worktree cleanup including their records. Respect the
  selected scope throughout. A request for inspection grants no permission
  to change anything.

### NEED-003 — Establish delivery from the actual changes

- **Status**: confirmed
- **Statement**: Determine whether the current version of the feature
  branch has been merged. A later advance, rewind or revert on the default
  branch cannot undo that fact. If A was merged and B was then added to
  the feature branch, retain the branch until B is also merged.
- **Evidence**: Use ancestry, historical integration records, a verified pull
  request or evidence of the actual changes for squash and rebase merges.
  If available evidence is insufficient, the user may explicitly confirm
  that this exact feature version was merged. Ordinary deletion approval
  does not establish a merge. Keep unresolved or unmerged work. Do not add
  a persistent merge ledger.
- **Retirement**: After branch and worktree removal, integrated feature
  records can establish delivery for cache cleanup. Disappearance alone
  cannot. Preserve uncommitted files under NEED-005.

### NEED-004 — Reclaim each feature’s review cache as a unit

- **Status**: confirmed
- **Statement**: Present the entire `features/<full-feature-name>/` directory
  in the repository’s shared review store as one selection. Establish the
  repository, feature, safe directory boundary and delivery. One approval
  covers all rounds, reports, evidence, logs, private copies and the ledger
  there. A device number change across restarts or incomplete round records
  must neither hide the directory nor block its removal. Disclose that
  removing evidence can require a fresh review.
- **Related behavior**: Keep automatic reclamation of disposable private work
  after each verified review handoff. Preserve required review evidence and
  formal records. List standalone reviews separately, protect active or
  uncertain use and offer completed idle items only for explicit selection.

### NEED-005 — Preserve valuable files before removing the worktree

- **Status**: confirmed
- **Statement**: Inspect staged, unstaged, untracked and ignored content.
  Identify what to delete, move, keep locally or recommend for version
  control. Verify duplicates before deduplication. Reproducible output can
  go with the worktree. Move local-only material into the default branch’s
  working directory and keep ignored files ignored. Move uncertain material
  there first, then analyze it, explain the recommendation and let the user
  decide what to do.
- **Conflicts**: If destinations conflict or multiple versions need preserving,
  show the differences and recommendations first. Await the user’s choice.
  Verify preservation before removing the source. Keep the worktree and branch
  until affected content is safe.

### NEED-006 — Follow an explicit request to commit through to merge

- **Status**: confirmed
- **Statement**: Recommendations leave the decision with the developer. Only
  when the user requests a commit, initiate and follow through on a separate
  branch with just the selected material. Commit there, merge through the
  project’s usual checks and approvals, verify delivery and clean up the extra
  branch and temporary workspace. Default to local delivery. Remote delivery
  needs applicable project permissions and user authorization. Preserve the
  [staged commit rules](../2026-1010-21225w-unified-staged-commit-analysis/requirements.md).

### NEED-007 — Verify and explain remaining work

- **Status**: confirmed
- **Statement**: Verify the resulting state. Report removed, moved, retained,
  failed and pending items, destinations, decisions still needed and measured
  space changes. Distinguish directory size reductions from free disk space.
  Identify what remains after partial failure and support continuation without
  repeating completed work. Never report unresolved cleanup as complete.

## Decisions

### DEC-001 — Give the agent and the helper distinct responsibilities

- **Status**: confirmed
- **Decision**: A small helper supplies a complete inventory and enforces the
  critical checks for the target, boundaries, delivery, authorization and
  preservation. The agent interprets evidence, analyzes files, explains
  choices and coordinates execution. Use ordinary Git capabilities where
  applicable. Avoid reproducing the full range of Git behavior.
- **Inventory**: Once the target is verified, list files independently of
  removal checks. Use Git to describe their state. Preserve what was
  learned if classification fails. Mark any unknowns and keep the checkout.
- **Reason**: Agent-only instructions risk overlooking ignored material.
  Extensive Git emulation adds substantial testing and maintenance costs
  without deciding what a project-specific file is worth.

### DEC-002 — Let the directory define manual feature cache scope

- **Status**: confirmed
- **Decision**: For NEED-004, the path of the Git common directory locates
  this repository’s external cache root. The exact feature directory name
  selects the entire review cache within it. A fresh clone at that path
  shares this cleanup scope, including the preceding clone’s same-name
  feature cache. Approval covers all cached rounds there, even if a report
  names a different feature. No individual claim, device number, ledger,
  round state or completion record determines eligibility.
- **Limits**: Require verified delivery, a safe directory boundary and
  approval for the observed selection. Protect adjacent directories,
  actual user files and formal records. Do not follow links out of scope.
  Raw logs and unpublished evidence can be lost and a full review may be
  necessary. Keep result reuse, automatic handoff and standalone review
  protections independent of this manual cleanup rule.
- **Reason**: The full feature directory name was chosen to answer the
  attribution question once. Reconstructing it from individual publications
  loses legitimate selections after a restart or partial removal.

### DEC-003 — Resolve complex Git dependencies with the agent

- **Status**: confirmed
- **Decision**: The helper checks direct dependencies on a local branch,
  checkout or registration and flags potentially relevant complex cases.
  The agent uses read-only Git in the relevant checkout to resolve them
  offline. Proceed only after verifying independence. Explain and preserve
  an affected item on a dependency or uncertainty. Continue unrelated steps.
- **Examples**: Prefer Git’s effective addresses over implementing URL
  rewriting. Refer complex fetch or push mappings, checkout expressions
  and file-based remote definitions to Git. Never fetch or push to test
  a dependency. Keep real Git tests for the handoff and critical outcomes,
  with repeated selection and interpretation cases in fast rule tests.
- **Reason**: Reimplementing Git’s configuration combinations has high
  verification cost. Silently overlooking a local consumer risks breaking
  another checkout.

## Constraints

### CON-001 — Constrain changes to the approved work

- **Status**: confirmed
- **Statement**: Protect existing default-checkout content, unrelated staging,
  formal project documents, work outside the selected scope, the primary
  checkout and fixed maintenance and auto-dev workspaces and branches.
  Pause affected steps on changed targets, conflicts, actual use or inability
  to preserve data safely. Never overwrite an unresolved destination.
  Preserve safe handoff of the invoking session before worktree removal.
  Protect other repositories and features. DEC-002 defines which cached
  review material belongs to a selected directory for manual removal.

### CON-002 — Demonstrate a significant, repeatable test speedup

- **Status**: confirmed
- **Statement**: Examine what each test actually verifies. Retire only coverage
  exclusive to canceled behavior. Move repeated combinations to fast rule
  tests. Concentrate real Git and filesystem tests on user workflows and
  critical risks. Preserve verification quality for retained capabilities,
  including review, installation, upgrade and supported platforms.
- **Evidence required**: Compare equivalent responsibilities before and after
  on the same machine with the same method. Account for execution time and
  effects on testing, commits, pushes, merges and releases. Do not count
  renaming tests, skipping platforms or deferring costs to release as savings.
  There is no fixed percentage target. The local 0.7.36 serial release sample
  spent about 888 cumulative seconds across the three cleanup and two feature
  cache test modules, about 49% of measured case time. This motivates the
  work without establishing the savings available. Follow the
  [CI quality requirements](../2026-1211-0244vb-cicd-efficiency/requirements.md)
  and compare [grouped case times](../../profile/strategies/S-2026-1217-02022x-1-group-parameterized-test-durations.md)
  under [comparable load](../../profile/strategies/S-2026-1211-0244vb-2-isolate-latency-profiling-from-heavy-runs.md).

### CON-003 — Present a coherent final workflow

- **Status**: confirmed
- **Statement**: Write the command, help and user documentation directly for
  the supported workflow. Explain the feature directory and actions a
  developer can take. Keep historical format comparisons and defensive
  compatibility wording out of these materials. Developers can ask a
  general-purpose agent to handle scattered historical data independently.

## Out of scope

### OUT-001 — Bound the command to cleanup after delivery

- **Status**: confirmed
- **Statement**: Exclude merging the original feature, discarding undelivered
  work, remote branch cleanup and service management. Ordinary development
  still retains worktrees at completion. Cleanup requires its own invocation.

## Decision history

This feature narrows the [original cleanup responsibilities](../2026-1214-0053m7-feature-cleanup/requirements.md)
and replaces their local discard and remote deletion options. NEED-004 and
CON-003 replace the individual item selection and historical reconstruction
requirements in [review caches by feature](../2026-1220-1054uv-feature-review-cache/requirements.md).
The round layout, review handoff, independent formal records and
[ordinary workspace isolation](../2026-1003-204985-feature-worktrees/requirements.md)
continue. NEED-005 authorizes the approved transfer into the default working
directory. NEED-006 keeps commits on a separate branch.

## Open questions and superseded entries

There are no open questions.

### DEC-004 — Require independent evidence of the original repository

- **Status**: superseded
- **Previous interpretation**: Applying the earlier
  [ownership constraint](../2026-1220-1054uv-feature-review-cache/requirements.md)
  to manual feature cache cleanup required excluding previous clones and
  checking for conflicting claims in individual publications. This protected
  prior occupants of the same path but made cleanup depend on surviving
  metadata.
- **Replacement**: [DEC-002](#dec-002--let-the-directory-define-manual-feature-cache-scope)
  replaces that interpretation only for manual removal of a selected feature
  cache. Independent verification still governs result reuse and handoff.

### DEC-005 — Require current default branch containment

- **Status**: superseded
- **Previous interpretation**: Current default branch contents were used
  to prevent loss of undelivered work. That test conflated a later rollback
  with an unmerged feature.
- **Replacement**: [NEED-003](#need-003--establish-delivery-from-the-actual-changes)
  retains the requirement to protect new work on the feature branch.

## Confirmation log

### 2026-12-22 — Final discovery approval

The maintainer confirmed NEED-001 through NEED-007, DEC-001, CON-001 through
CON-003 and OUT-001. Approval included separate handling of standalone reviews,
local delivery by default, authorization for remote steps and a measurable
speedup without a numeric threshold. The maintainer requested automatic
progression under the project configuration.

### 2026-12-23 — Directory scope and Git dependencies

The maintainer confirmed DEC-002 and DEC-003, refining NEED-004, DEC-001
and CON-001. The maintainer accepted the loss of raw review evidence and
the possible need for a fresh review. Other requirements remain in force.
The maintainer requested updates to the specification, design, plan and
tasks and continued automatic development under the project configuration.

### 2026-12-23 — File discovery before removal decisions

After the fifth review the maintainer confirmed the inventory rule in
DEC-001. Keep the procedure simple. List the known files first and use
Git to supplement that list. A submodule or a pending operation must
not hide the other files. The maintainer authorized continued repairs
and verification.

### 2026-12-23 — Merge history of the current feature version

The maintainer confirmed the A/B example, explicit confirmation when
records are insufficient, and no new ledger. This revises NEED-003.
The protection of local files and the separate approval for removal remain.

### 2026-12-23 — Independent repository names

The maintainer confirmed that every discovered independent repository
root must be returned directly, including on locked and busy checkouts.
List the directory names without entering, moving or removing them.
This clarifies DEC-001 and NEED-005.
