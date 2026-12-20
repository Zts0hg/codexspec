# Confirmed requirements for review coverage and self-contained records

**Feature ID**: `2026-1219-2119e6`
**Status**: Confirmed
**Last confirmed**: 2026-12-19

Only entries marked confirmed govern downstream work.

## Background

An earlier review could account for every issue it had already identified and
still miss another way to trigger the same failure. In a later round a small
edit could also bring every file back into scope, because all files shared one
reviewer. These problems call for two different checks. Within a round, identify
other ways the same behavior can fail. Between rounds, establish which behavior
the repair could have changed.

A separate conflict affects handover. The [review output instructions](../../../templates/review-code/change-review.md)
at baseline `4a93a66` required a local records path in the formal report. The
[implementation instructions](../../../internal/command_templates/sources/implement-tasks.md)
required the caller to preserve that report's wording. Following both instructions
put machine-local references into permanent project documents. A reference could
remain even when the document already contained the whole report. Conversely, a
document without references could still lack the final review.

## Needs

### NEED-001 — Find related failures during the same review

- **Status**: confirmed
- **Statement**: When `review-code` identifies a defect, derive the rule that
  should hold from the applicable requirements and trace how the code implements
  it. Use both sources to look beyond the reported example. Check relevant input
  combinations, alternative entry points, callers and equivalent implementations
  within the affected behavior. Follow each relevant path through to the
  observable outcome, including what a user actually sees.
- **Evidence**: Explain which cases were checked, which failed, what established
  each result and what remains unverified. A claim that related cases were
  checked is insufficient. A material unchecked case prevents a passing verdict.
  Keep the search grounded in the change and its effects.
- **Example**: If three sources are mutually exclusive, starting with a conflict
  involving the first source should also uncover a conflict between the other
  two. If the actual rule permits a higher-priority source to override another,
  verify that behavior without reporting a false conflict.
- **User evidence**: “我们这次优化不能简单认为加一些模糊的约束或者规则就可以解决这个问题”

### NEED-002 — Relate repairs across rounds by the cause established in code

- **Status**: confirmed
- **Statement**: `implement-tasks` independently verifies each finding and
  identifies the decision, state change or data flow that produced the failure.
  Compare that explanation with earlier findings. When the cause recurs, apply
  the existing systematic debugging procedure to the known occurrences together,
  check other affected paths, repair the common cause and verify the results
  with regression tests or repeatable checks. Treat similar symptoms with
  different causes separately.
- **Evidence**: Preserve enough information to explain why occurrences belong
  together or require separate fixes. A distinct title for each finding does
  not establish distinct causes. Keep the identity, disposition and outstanding
  checks of each finding even when a single repair addresses several.
- **Basis**: [Systematic coverage, NEED-003](../2026-0829-0035hy-review-code-systematic-coverage/requirements.md),
  [review convergence, NEED-004 and DEC-006](../2026-1008-1952ti-review-convergence/requirements.md)
  and the candidate guidance on [checking related occurrences in one round](../../profile/strategies/S-2026-0814-1548g5-1-sweep-sibling-class-defects-in-same-review.md).

### NEED-003 — Focus incremental review on what the repair can affect

- **Status**: confirmed
- **Statement**: After a repair, review the changes, affected behavior and
  callers, and every outstanding check from earlier rounds. Include affected
  callers even if their files did not change. Reuse established coverage for
  unchanged evidence when the work is demonstrably independent of the change.
  Sharing a reviewer is insufficient evidence of a dependency.
- **Uncertainty**: If the impact cannot be established, expand the scope as
  needed and explain why. Retain a complete inventory. Distinguish what was
  checked afresh from what was carried forward. A broad change can legitimately
  require a complete review.
- **User evidence**: “查本次改动、受影响的调用方和仍未解决的问题。能证明无关且没变的部分沿用上次结果。影响范围判断不清时扩大检查，并说明理由。最后仍完整审一次。”
- **Basis**: [Incremental review and final acceptance](../2026-1008-1952ti-review-convergence/requirements.md)
  and the candidate guidance on [retaining unfinished checks](../../profile/pitfalls/P-2026-0829-0035hy-4-retain-unfinished-cross-round-obligations.md).

### NEED-004 — Make every formal review report independent of local storage

- **Status**: confirmed
- **Statement**: `review-code` produces a self-contained formal report for both
  standalone and workflow reviews. Identify the reviewed version, scope, verdict,
  findings, supporting evidence, verification performed, outcomes and limitations
  directly in the report. Keep applicable coverage, maintenance and follow-up
  information. A reader must be able to understand the result without access to
  the original machine, conversation or review cache.
- **Boundary**: Omit review-cache paths and links throughout the formal report
  and the feature documents under `.codexspec/specs/`. A version identifier or
  fingerprint identifies the reviewed state. It cannot substitute for the
  evidence. References to project source and related project documents remain
  useful. Full machine results, command receipts and raw logs may stay external.
- **Change to earlier behavior**: This supersedes the instruction to include
  the external records path in the human report. Produce a portable report at
  the source so the caller can preserve the original findings and verdict.
- **User evidence**: “所有正式报告都不写缓存路径。运行时需要定位缓存的，交给工具或调用方在报告之外处理。”

### NEED-005 — Keep one continuous account of feature acceptance

- **Status**: confirmed
- **Statement**: `implement-tasks` owns the ongoing acceptance record for the
  feature. Preserve each formal round in `review-code.md`. In `implementation.md`,
  explain how findings were handled, what changed, how the result was verified
  and which later review confirmed it. Connect the two accounts with working
  project-relative links. Preserve earlier failures and the actual final
  outcome against the version reviewed.
- **Continuity**: A commit, a pull request, a pause or a new conversation does
  not end or restart the same acceptance process. Continue recording the rounds
  and their outcomes in order. Keep the current summary consistent with the
  latest evidence. An ordinary exploratory review remains read-only and does
  not update project files.
- **Acceptance check**: With external review storage inaccessible, verify that
  the feature documents alone explain the review history, decisions, repairs,
  checks, remaining limitations and final state. A document missing a material
  result fails this check even if it contains no cache references. A document
  with the full text but a local cache reference also fails. Preserve the
  distinction between record delivery and the actual code-review verdict.
- **Basis**: [Continuous implementation records, DEC-003 and DEC-004](../2026-1210-143463-implementation-records/requirements.md)
  and [concise review records, DEC-001 and CON-001](../2026-1212-123798-concise-implementation-records/requirements.md).
- **User evidence**: “也属于implement-tasks环节，不用单独列出和强调。”

## Decisions

### DEC-001 — Evaluate discovery by running the commands on unseen cases

- **Status**: confirmed
- **Decision**: Exercise the actual commands on varied, project-independent
  examples. Seed multiple failures with the same cause alongside similar correct
  behavior. Reveal only one occurrence to the reviewer. Keep the expected answers
  separate from the review input. Check whether the same round finds the other
  qualifying occurrences, avoids false positives and leads to verified repairs
  across the affected cases. Record actual outcomes and misses.
- **Reason**: Counting completed items cannot detect a case omitted from the
  original list. Template assertions and prerecorded answers alone cannot establish
  discovery quality. The requirements do not mandate a new tracking program.
- **Basis**: [Live review evaluation, DEC-038](../2026-0713-2221gs-review-code-reliability/requirements.md)
  and the candidate guidance on [checking the behavior a case claims to test](../../profile/pitfalls/P-2026-0829-0035hy-3-fixtures-assert-semantic-premise-not-proxy.md).
- **User evidence**: “优先解决发现遗漏的问题，用真实执行结果验收，不预先指定必须新增程序。”

### DEC-002 — Demonstrate selective reuse and complete final acceptance

- **Status**: confirmed
- **Decision**: Demonstrate both outcomes in actual repair and review sequences.
  For a local change with demonstrably unrelated code, show that the unrelated
  coverage was reused. For a shared behavior change, show that the affected
  unchanged callers were examined. Verify the actual work and its evidence.
  The label “incremental” alone establishes neither result.
- **Final acceptance**: Keep the independent complete review after an incremental
  pass. An incremental pass alone never completes acceptance. If the complete
  review requires repairs, follow the existing repair and review sequence.

### DEC-003 — Keep temporary report locations separate from permanent records

- **Status**: confirmed
- **Decision**: A workflow may keep a separate temporary file to locate reports
  during execution, in the review area or in the project directory. Keep it
  out of formal documents and commits. The workflow using the file cleans it
  up itself once it is no longer needed. This grants no authority to remove
  historical results or evidence still in use.
- **User evidence**: “可以在过程中增加一些报告位置索引信息在额外的文件中（可以是在评审目录，也可以在项目目录然后评审完毕之后自行清理）”

## Constraints

### CON-001 — Preserve review quality across projects

- **Status**: confirmed
- **Statement**: Apply the requirements across languages, projects and business
  rules. Derive expected behavior from the project under review. Keep existing
  project-mandated tests, verification requirements, independent review,
  handling of all admitted defect priorities and the complete final review.
  Retain the existing [automatic maintenance policy](../2026-1011-105126-review-code-standards/requirements.md).
  Reusing unaffected review coverage does not relax testing requirements.
- **User evidence**: “保持项目规定的检查和现有验证要求。本次集中解决重复审代码、漏查同类问题和文档依赖缓存。”

## Out of scope

### OUT-001 — Leave cleanup, historical migration and round limits unchanged

- **Status**: confirmed
- **Statement**: Do not change [cleanup behavior or authorization](../2026-1214-0053m7-feature-cleanup/requirements.md).
  Do not introduce a fixed round cap, a separate review category for resumed
  acceptance, a special upgrade procedure or a bulk rewrite of completed
  features. Apply the self-contained record requirement to the feature being
  worked on as a whole.
- **User evidence**: “我们不改动cleanup” and “让文档从头到尾都能独立阅读。”

## Open questions

None. No open decision blocks specification generation.

## Superseded entries

None in this feature.

## Confirmation log

### 2026-12-19 — Final requirements confirmation

- **Summary presented**: Same-round discovery and cross-round repair by cause,
  selective incremental review with complete final acceptance, self-contained
  reports, continuous implementation records, optional temporary indexes,
  live evaluation and preserved workflow boundaries.
- **User confirmation**: “确认以上内容，写入 requirements.md，本次到这里。”
- **Entries confirmed**: NEED-001, NEED-002, NEED-003, NEED-004, NEED-005,
  DEC-001, DEC-002, DEC-003, CON-001 and OUT-001.
- **Delivery scope**: This interaction ends with the confirmed requirements.
  The project automation setting remains unchanged.
