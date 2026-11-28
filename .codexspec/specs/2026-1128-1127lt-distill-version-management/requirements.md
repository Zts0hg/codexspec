# Confirmed Requirements: Distill Version Management

**Feature ID**: 2026-1128-1127lt
**Status**: Confirmed
**Last Confirmed**: 2026-11-28

## Authority Rules

Only entries marked confirmed are binding. Superseded entries retain their replacement
reference. The final stage summary was explicitly confirmed on 2026-11-28, including
the user's clarification that recovery concerns failures while committing distill content.

## Context and Existing Authority

Automatic distill currently writes profile records after successful command completion
but does not arrange a commit. Records produced after a feature's last code commit can
remain uncommitted and miss integration. The intended improvement is clear ownership
of automatically generated knowledge without making knowledge management a prerequisite
for development success.

Relevant unchanged decisions:

- [Self-evolution requirements](../2026-0809-2219gg-self-evolution/requirements.md),
  CON-004 and DEC-003: profile Markdown uses Git history as its audit ledger;
  automatic capture is embedded in wrap-up commands.
- [Distill effectiveness requirements](../2026-0814-1548g5-distill-effectiveness/requirements.md),
  NEED-005 and CON-002: capture also occurs during development; repeated triggers
  process only new knowledge; automatic extraction remains non-blocking.
- [Unified staged commit analysis](../2026-1010-21225w-unified-staged-commit-analysis/requirements.md),
  NEED-001/002 and CON-001/002: the caller prepares staging, commit-staged generates
  messages from that exact input, and committed content must match analyzed content.
- [Feature worktrees](../2026-1003-204985-feature-worktrees/requirements.md),
  NEED-003 and DEC-004: knowledge writes use the selected feature or maintenance
  workspace, including the existing fixed auto-dev workspace when delegated.

The no-Git-mutation sentence in commit-staged's existing automatic-distillation
section is superseded only to allow the separate knowledge commit defined here.
Its original staging boundary and original commit remain protected.

## Needs

### NEED-001: Leave manually initiated distill commits to the user

- **Status**: confirmed
- **Statement**: A manually initiated distill, including manual review and
  consolidation of records, must not automatically stage or commit its results.
  The user chooses when and how to commit them.
- **Rationale**: In a manual invocation, the user's attention is already on the
  knowledge operation and the submission decision belongs to the user.
- **User Evidence**: "手动调用确实应该由用户来判断何时提交，因为手动调用的情况下用户的决策注意力已经在distill本身，交给用户决策更合适。"
- **Confirmed At**: 2026-11-28

### NEED-002: Commit each automatic distill change independently and locally

- **Status**: confirmed
- **Statement**: Each automatic distill invocation that produces actual profile
  changes must arrange one separate local Git commit containing those changes.
  This covers capture during development, including non-SDD work, implement-tasks
  completion, and distill invoked automatically by commit-staged or pr. An
  invocation with no actual change must not create an empty commit. Existing
  trigger conditions, auto_distill configuration behavior and knowledge
  deduplication remain applicable.
- **Rationale**: Knowledge must have an identifiable versioned change rather than
  being left behind after feature development and integration.
- **Timing**: commit-staged's automatic distill runs after its original successful
  commit. The knowledge commit is subsequent and independent. pr's automatic
  distill runs after successful description generation; its responsibility
  remains generating the PR/MR description.
- **User Evidence**: "开发过程中的distill调用应该将每次distill的内容单独提交成独立的commit。"
  "commit-staged 自动调用也是触发了distill之后如果整理了内容则也提交成独立的commit"
  The user confirmed the final summary including implement-tasks and pr.
- **Confirmed At**: 2026-11-28

## Constraints

### CON-001: Recover distill-content commit failures without blocking the caller

- **Status**: confirmed
- **Statement**: Automatically handle recoverable commit failures occurring while
  committing distill content and retry. If recovery still cannot complete the
  commit, retain the knowledge content and briefly report the incomplete
  knowledge commit. The main workflow must continue; its result must not be
  downgraded and subsequent automatic stages must not be blocked by this
  additional knowledge-management operation. Do not retry indefinitely.
- **Scope**: This recovery obligation concerns committing distill content, not
  arbitrary business-code commits or unrelated failures in the main workflow.
- **User Evidence**: "自动distill本身绝对不该阻塞主流程，就像我们现在的方式一样，我们增加独立commit也是为了内容管理更加清晰，不能引入阻塞主流程的问题导致本末倒置。"
  Final clarification: "自动处理distill内容提交过程中出现的可恢复的提交失败并重试"
- **Confirmed At**: 2026-11-28

### CON-002: Isolate the current distill changes and preserve caller-owned state

- **Status**: confirmed
- **Statement**: A knowledge commit must contain only changes produced by that
  distill invocation, including applicable additions, updates and deletions.
  Preserve user-owned existing working-tree and staging changes, including
  records left by manual distill. Do not amend, replace or otherwise rewrite an
  already completed business commit.
- **User Evidence**: The confirmed final summary requires "知识提交只包含本次 distill 的改动，保护用户已有改动和暂存内容，不修改已完成的业务 commit。"
- **Confirmed At**: 2026-11-28

### CON-003: Preserve commit analysis and prevent recursive distillation

- **Status**: confirmed
- **Statement**: Knowledge commits must use commit-staged analysis and the existing
  commit validation mechanisms. Staging remains the calling workflow's
  responsibility. The internal knowledge commit must not trigger another distill
  invocation. A preview-only commit-staged invocation remains free of commits
  and automatic distillation.
- **User Evidence**: The confirmed final summary requires "知识提交仍使用 commit-staged 分析及现有提交校验；知识提交本身不再触发新一轮 distill，避免递归。"
- **Confirmed At**: 2026-11-28

## Out of Scope

### OUT-001: No added remote push or PR publication behavior

- **Status**: confirmed
- **Statement**: This feature adds local knowledge commits only. It must not add
  pushes, remote PR/MR creation or merge behavior. pr remains a description
  generator.
- **User Evidence**: "pr是只生成pr说明，不进行推送操作。那么distill调用也只需要考虑commit。"
- **Confirmed At**: 2026-11-28

## Open Questions

None. No user decision remains open for specification generation.

## Superseded Entries

No confirmed entry in this feature is superseded. The initial remote-push proposal
was withdrawn before final confirmation; OUT-001 records the confirmed scope.

## Confirmation Log

### 2026-11-28: Final stage summary

- **Summary Presented**: Manual distill leaves committing to the user; every
  automatic invocation with actual knowledge changes creates its own local
  commit; automatically recover and retry distill-content commit failures,
  retaining content and continuing the main workflow if recovery cannot finish;
  preserve unrelated working-tree/staging changes and completed business
  commits; retain commit-staged analysis and commit validation while suppressing
  recursive distill; add no pushes and keep pr as description generation only.
- **User Confirmation**: "确认。可以把“自动处理可恢复的提交失败并重试” 要说得更加清楚是 “自动处理distill内容提交过程中出现的可恢复的提交失败并重试”"
- **Entries Confirmed**: NEED-001, NEED-002, CON-001, CON-002, CON-003, OUT-001.
