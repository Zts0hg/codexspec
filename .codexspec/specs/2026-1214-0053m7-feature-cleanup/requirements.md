# Confirmed requirements for feature cleanup

**Feature ID**: `2026-1214-0053m7`
**Status**: Confirmed
**Last confirmed**: 2026-12-14

Only entries marked confirmed govern downstream work. The decisions apply to the
product. They grant no permission to clean an existing user's repositories.

## Background

Large verification copies can accumulate before delivery. In one reported case,
removing eight obsolete mirrors reduced a repository's review directory from
about 11 GiB to 0.99 GiB while retaining the evidence. Another project accumulated
about 26 GiB in 13 rounds. These are observations, not capacity targets.
A merged worktree can still contain the only copy of assets, useful tests,
receipts and references from local services. A Git branch alone holds a reference.

The [worktree policy](../2026-1003-204985-feature-worktrees/requirements.md)
retains worktrees at completion. Manual cleanup adds a separately authorized path.
[Incremental review](../2026-1008-1952ti-review-convergence/requirements.md) and
[readable records](../2026-1212-123798-concise-implementation-records/requirements.md)
still require reliable evidence. A [documented interruption](../2026-1211-0244vb-cicd-efficiency/implementation.md#event-46)
lost active receipts and forced a fresh complete review. The existing
[review store](../../../templates/review-code/change-review.md) is shared across
a repository's worktrees. Its result layout does not establish ownership of
arbitrarily named temporary directories.

## Needs

### NEED-001 — Reclaim disposable copies after each review round

- **Status**: confirmed
- **Statement**: Automatically reclaim only the round's exclusive, finished
  verification mirrors, dependency copies and regenerable temporary outputs.
  Wait for every consumer to exit, independent preservation of necessary evidence
  and verified handoff to the caller. A defect verdict alone does not require
  keeping the mirror. Retain and explain interrupted, still-needed, explicitly
  retained or uncertain cases, including reproductions and incomplete handoffs.
- **Reason**: Contain peak usage during development, including long repair loops
  that may never reach delivery.

### NEED-002 — Separate new temporary data by repository and round

- **Status**: confirmed
- **Statement**: Use a consistent temporary layout and record ownership and use.
  Preserve the existing external results location. Inspect earlier data in place.
  Neither directory names nor age alone prove that a copy is disposable.

### NEED-003 — Provide a repository-scoped assistant command

- **Status**: confirmed
- **Statement**: Provide `$codexspec:cleanup` and `/codexspec:cleanup`.
  Default to the current repository. Allow restriction to a feature, caches only
  or branches and worktrees only. The assistant interprets project context.
  A bundled tool performs deterministic checks and operations. Ship it with
  initialized projects and the Claude plugin so Python 3.11+ and Git suffice
  without a persistent CodexSpec CLI. Existing commands retain their prerequisites.

### NEED-004 — Explain cleanup opportunities before acting

- **Status**: confirmed
- **Statement**: Start with a read-only inventory showing usage, estimated
  reclaimable space, supporting evidence, risks, reasons to keep items and the
  proposed actions. Prefer idle disposable copies. List finished, unneeded
  external results and logs separately and explain that their removal can force
  a complete review. Keep live, shared with an active consumer or uncertain data.

### NEED-005 — Account for work beyond committed files

- **Status**: confirmed
- **Statement**: Inspect ordinary CodexSpec feature branches, worktrees, Git
  registration and CodexSpec records, including verified obsolete remnants when
  other components have gone. Check commits, staged and unstaged changes,
  untracked and ignored files, and discoverable service and task dependencies.
  Compare content and intended use to distinguish valuable material, duplicates
  and regenerable outputs. A clean Git status alone is insufficient.

### NEED-006 — Assist with authorized integration and removal

- **Status**: confirmed
- **Statement**: Support selected commits, local default-branch integration,
  preservation at the appropriate destination, explicit discard, stopping or
  redirecting specified local services and tasks, and verification before
  removal. Permit worktree removal while retaining the branch. Keep useful
  assets, code, tests and records where they belong. Never create a blanket
  backup or separate archive as a substitute for analysis.

### NEED-007 — Report verified outcomes and support retry

- **Status**: confirmed
- **Statement**: Report completed, retained and failed items, remaining work and
  verifiable directory usage changes. Distinguish estimates and directory size
  reductions from actual free disk space. Allow reinspection and continuation
  after partial failure.

## Constraints

### CON-001 — Require informed authorization for manual actions

- **Status**: confirmed
- **Statement**: Manual analysis is strictly read-only until the user sees the
  proposal and authorizes actions. One approval can cover selected steps. Require
  express selection for discarding unique content, deleting historical results,
  operating services or tasks, and deleting a remote branch. Recheck each step.
  Pause affected operations on changed targets or new risks. Inspection alone
  never implies permission to execute.
- **User evidence**: “在得到授权之前只进行协助收尾的只读分析，得到授权才可以执行收尾操作。”

### CON-002 — Preserve unrelated and protected state

- **Status**: confirmed
- **Statement**: Protect unrelated content and staging, other features and
  repositories, authored development documents and formal review records.
  Never remove the primary checkout or fixed maintenance and auto-dev workspaces
  or their branches. Unresolved dependencies or uncertain identity prevent
  deletion. Preserve applicable verification and [commit safeguards](../2026-1010-21225w-unified-staged-commit-analysis/requirements.md).
  Validate actual paths and ownership, including redirected paths.
- **Evidence**: [Redirected paths](../../profile/pitfalls/P-2026-1128-1127lt-2-windows-junctions-bypass-symlink-only-guards.md)
  and [hidden local edits](../../profile/pitfalls/P-2026-1017-0958co-1-git-eol-layout-is-not-cleanliness.md)
  illustrate risks to unrelated content.

### CON-003 — Preserve review quality across callers

- **Status**: confirmed
- **Statement**: Apply the same temporary-copy rules to standalone and workflow
  code reviews. In standalone use, verify the result is deliverable and independent
  of the copy. Report cleanup failure and residual data without changing verdicts,
  weakening evidence requirements or interfering with active reviews.

### CON-004 — Protect the invoking session

- **Status**: confirmed
- **Statement**: Limit branch and worktree operations to verified ordinary
  CodexSpec features. Leave a targeted working directory safely before removing
  it. If the session cannot move to an independent location, retain it and explain.

### CON-005 — Separate the published menu from the upcoming command set

- **Status**: confirmed
- **Statement**: Validate the marketplace selection for the current published
  tag separately from the new distribution bundle and its required helpers.
  Preserve release order. The release procedure updates the public menu and
  version together only after the corresponding tag exists. Do not publish
  a version in this feature.
- **Evidence**: The [release order](../2026-1130-1037dt-internal-release/requirements.md)
  requires tags before marketplace references. The current published tag
  lacks the cleanup command.

## Decisions

### DEC-001 — Use local ancestry by default and allow informed discard

- **Status**: confirmed
- **Decision**: Check containment of the feature tip by the local default branch.
  Local cleanup may proceed before pushing, with disclosure. Explain changes and
  history at risk after squash, rebase or missing integration. Retain the branch
  by default in these cases. Allow explicit discard of that specific local branch
  even with unmerged changes after listing them and obtaining informed consent.
  This exception does not authorize disposal of other content.

### DEC-002 — Separate remote deletion from local cleanup

- **Status**: confirmed
- **Decision**: Default to local operations. Disclose known remote status and
  uncertainty. Never push code incidentally. Only delete a remote feature branch
  on a direct request and separate authorization after fresh verification that
  the specified remote's default branch contains the exact target commit.
  The local discard exception never applies remotely.

### DEC-003 — Keep the existing upgrade command for previously installed clients

- **Status**: confirmed
- **Decision**: Continue to support `codexspec scan <path> --upgrade` in one
  step with the previously installed program. That program applies the files
  returned by the new version. It may replace a clean, already committed
  project customization at a newly introduced CodexSpec installation path
  for the selected host. The affected locations are
  `.codexspec/scripts/cleanup-helper.py`,
  `.claude/commands/codexspec/cleanup-helper.py`,
  `.claude/commands/codexspec/cleanup.md` and
  `.agents/skills/codexspec-cleanup/SKILL.md`.
  The original content remains recoverable from Git. Preserve the previous
  caller's checks on local changes and uncertain Git state.
- **Boundary**: This narrowly qualifies CON-002 only for an older upgrade
  caller without the ownership check. A current caller protects differing
  unrecorded files. Keep unrelated commands, initialization, language changes
  and cleanup itself outside this exception.
- **Reason**: Ordinary users should be able to upgrade their projects without
  a separate preliminary installation. The existing
  [upgrade workflow](../2026-1017-0958co-project-installations/requirements.md)
  leaves file application with the already installed caller.

## Exclusions

### OUT-001 — Bound the product surface

- **Status**: confirmed
- **Statement**: No new configuration switch, public terminal cleanup command,
  cross-project scan, system cache cleanup, bulk cache migration, automatic
  feature merge or automatic branch or worktree removal. Retain existing
  completion behavior outside round-owned temporary data.

## Open questions and superseded entries

None. No outstanding assumptions or blockers for specification generation.

## Confirmation log

### 2026-12-14 — Final discovery confirmation

The user explicitly confirmed NEED-001 through NEED-007, CON-001 through CON-004,
DEC-001, DEC-002 and OUT-001, including standalone handoff, measured outcome
reporting and protection of the invoking session. The user selected continuation
under the project's automatic progression setting.

### 2026-12-14 — Plugin distribution clarification

The user confirmed CON-005 after reviewing the incompatible menu checks.
The release check and procedure changes are in scope. Publication is excluded.
No earlier decision is superseded.

### 2026-12-14 — Upgrading from an earlier installation

The user confirmed DEC-003 after a reproduction with a custom committed
`.codexspec/scripts/cleanup-helper.py`. Keep the usual single upgrade step.
The user accepted replacement in that specific legacy case.
