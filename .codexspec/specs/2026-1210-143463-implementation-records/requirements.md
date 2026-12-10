# Confirmed Requirements: implementation-records

**Feature ID**: `2026-1210-143463`
**Status**: Confirmed — design-stage boundary resolved
**Last Confirmed**: 2026-12-10

## Authority Rules

- Only entries with `Status: confirmed` are binding downstream inputs.
- Open proposals and AI assumptions require explicit confirmation.
- Replaced decisions remain with `Status: superseded` and a replacement link.
- Topic confirmation does not constitute final discovery confirmation. With
  `workflow.auto_next: true`, advance only after the final summary is confirmed
  and all material choices are resolved.

## Context and Existing Decisions

The implementation workflow already updates task completion, records blockers in
`issues.md`, validates and repairs review findings, and reports verification and
review outcomes. Its external review store holds individual results and a loop
ledger. These mechanisms do not establish one standard human-readable feature
record of significant implementation events, findings, repairs and final results.

Relevant sources and decision evolution:

- `2026-0623-1658cw-implement-tasks-code-review/requirements.md` introduces final
  review and test-safe repairs. Later review requirements replace its original
  severity vocabulary, non-code exclusion and fixed round limit.
- `2026-0713-2221gs-review-code-reliability/requirements.md` establishes strict
  PASS/FAIL/INCONCLUSIVE results, independently verified repairs and complete
  feature acceptance.
- `2026-0829-0035hy-review-code-systematic-coverage/requirements.md` establishes
  coverage evidence, caller-owned follow-up and independent reviewers.
- `2026-1008-1952ti-review-convergence/requirements.md` and `design.md` establish
  incremental repair reviews, fresh complete final review and external records.
- `2026-1011-105126-review-code-standards/requirements.md` adds separately
  assessed maintenance suggestions and configuration-controlled application.

The paths above are feature directories under `.codexspec/specs/`. Current
behavior is defined by `internal/command_templates/sources/implement-tasks.md`
and `templates/review-code/change-review.md`. External review-record write
failure currently does not change the defect verdict; DEC-002 adds a separate
implementation delivery obligation for the human-readable records. DEC-003
separates repository-local human review archives from the existing external runtime
store; those archives do not replace the runtime state or its isolation rules.

## Needs

### NEED-001: Preserve key implementation events and final results

- **Status**: confirmed
- **Statement**: Each feature's implement-tasks workflow must provide a persistent,
  human-readable implementation record for review and later investigation. It
  must cover significant implementation events and final results, with particular
  emphasis on the problems identified in every review round and their treatment.
- **User Evidence**: “我是希望能够看到关键过程+最终结果，比如review的时候每次发现的问题以及如何修复的记录。”

### NEED-002: Trace review findings through verification, repair and re-review

- **Status**: confirmed
- **Statement**: Record each review round's scope, reviewed code state and verdict.
  For every reported problem, retain its identity, location, trigger and impact;
  the implementer's independent verification; actual repairs and their technical
  rationale; relevant verification and outcomes; and subsequent review disposition
  and current status. Preserve significant unsuccessful repairs and regressions
  when they explain how the final solution was reached. Distinguish an applied
  change, passing checks and resolution confirmed by independent re-review.
  A final PASS must not erase earlier problems and their treatment.
- **User Evidence**: The user adopted the proposed per-round problem, verification,
  repair and re-review record with “采纳建议”.

### NEED-003: Retain explanations for findings that are not repaired

- **Status**: confirmed
- **Statement**: Retain refuted findings with their evidence, unresolved findings
  and matters requiring a user decision. Record the treatment of maintenance
  suggestions, including applied, reported-only and refuted or inapplicable items,
  without conflating suggestions with mandatory defect repairs. A problem must
  not disappear from the record merely because no code edit was made for it.
- **User Evidence**: Adoption of the proposal to retain false-positive evidence
  and maintenance-suggestion dispositions.

### NEED-004: Record verification evidence at repair and feature level

- **Status**: confirmed
- **Statement**: Record the tests or deterministic checks relevant to each repair
  and their actual outcomes. Also provide a final feature-level verification
  summary identifying necessary checks actually executed, their results, skipped
  or unavailable verification and reasons, and the code state to which the evidence
  applies. Include relevant scenario-to-test coverage information without copying
  an existing authoritative table unnecessarily. Planned verification must not be
  presented as executed, nor a local repair check as proof of whole-feature completion.
- **User Evidence**: Adoption of repair-local verification plus a final verification
  summary within the unified implementation record.

### NEED-005: Update the record during work and retain interrupted progress

- **Status**: confirmed
- **Statement**: Update the record at significant events rather than constructing
  it only after success. Preserve important implementation changes, review rounds,
  repair outcomes and blockers. On interruption or blockage, retain completed
  progress and unresolved work so a reader can identify where execution stopped
  and what remains. Organize the final result when execution ends.
- **User Evidence**: Adoption of event-time updates, retained problem history and
  useful records for interrupted execution.

### NEED-006: Provide a concise, self-contained entry point

- **Status**: confirmed
- **Statement**: Summarize current completion, remaining blockers, significant
  implementation deviations and their basis, and final verification and review
  conclusions. Keep the overview short when implementation follows the existing
  design. Readers must be able to understand key facts without the conversation
  or access to a particular machine's review cache. Link to source artifacts and
  existing issue records when they provide detail.
- **User Evidence**: Adoption of one readable implementation record with a short
  overview, relevant references and no dependency on local cache access for key facts.

### NEED-007: Navigate between review evidence and implementation actions

- **Status**: confirmed
- **Statement**: Provide working relative Markdown links from implementation
  treatment entries to the relevant review round and finding, and to subsequent
  re-review evidence. Keep the problem summary, actual repair and outcome readable
  in implementation.md without requiring repeated navigation. Preserve the full
  review description and evidence in review-code.md. Each round is a section of
  that shared file, not a required separate document. Organize related records so
  readers can trace initial implementation, review findings, repair attempts and
  later independent verification in both directions.
- **User Evidence**: After clarification of file-and-section links, the user said
  “明白，采纳你建议的这套组织方式”.

## Constraints

### CON-001: Preserve the existing artifact responsibilities

- **Status**: confirmed
- **Statement**: Do not repeat the architecture, plan, full task list or exhaustive
  file-by-file changes merely to populate the record. Continue using `tasks.md`
  for task progress. Existing `issues.md` may hold blocker details with links from
  the implementation record; an issue file is unnecessary when there are no issues.
  Requirement or design changes belong in their authoritative artifacts; the
  implementation record references those decisions rather than establishing a
  competing authority.
- **User Evidence**: Adoption of the proposed short overview and reuse of existing
  tasks, issues and authoritative requirement/design records.

### CON-002: Preserve review independence and the existing review command

- **Status**: confirmed
- **Statement**: Archive the actual review-code output through the implementation
  workflow, preserving the reviewer's read-only role and independent judgment.
  The archive concerns the implementation, including code, tests and related
  artifacts; it is not merely a review of implementation.md. No new review command
  is required. Human archival links do not authorize passing previous correctness
  conclusions or repair-success claims to a fresh reviewer.
- **User Evidence**: Adoption of the two-document organization following the
  explanation of actual review output, existing review-code and independent review.
- **Existing Authority**: Review independence and neutral follow-up are established
  by the systematic-coverage and review-convergence requirements cited above.

## Decisions

### DEC-002: Record completeness is an implementation delivery condition

- **Status**: confirmed
- **Decision**: A missing or incomplete implementation record prevents implement-tasks
  from declaring the entire workflow complete. Preserve an independently established
  code-review PASS as that review's result; record-delivery failure must not rewrite
  it into a code defect or imply that implementation delivery is complete.
- **Alternatives Rejected**: Best-effort recording that reports a warning but still
  allows implement-tasks to declare complete delivery when the record is missing.
- **User Evidence**: “作为交付条件（推荐）：代码审查 PASS 可保留，但记录缺失或不完整时，implement-tasks 仍不能宣告全部完成。”

### DEC-003: Separate implementation actions from formal review reports

- **Status**: confirmed
- **Decision**: Use two feature-local artifacts: implementation.md and review-code.md.
  implementation.md contains concise current status and final results, significant
  implementation events, finding verification and treatment, repair verification,
  final verification summary and unresolved matters or issue links. review-code.md
  preserves each round's formal report, scope, reviewed code state, findings,
  maintenance suggestions, evidence, follow-up verification and verdict, with a
  latest-review summary. Implementation actions may summarize and link review
  facts; they must not rewrite the originating review conclusion. A separate
  verification.md remains optional, not a standard third required document.
- **Supersedes**: DEC-001's single-document organization. All unaffected information
  requirements and the delivery condition remain effective for the two records.
- **Alternatives Rejected**: Keeping the formal review reports and implementation
  treatment in one mandatory document; adding a mandatory separate verification file.
- **Reason**: Formal reviewer conclusions and implementer actions have different
  sources and should be directly inspectable while retaining connected history.
- **User Evidence**: “明白，采纳你建议的这套组织方式”, after the two-document organization
  and cross-document links were explained.

### DEC-004: Organize chronologically with explicit problem and task relationships

- **Status**: confirmed
- **Decision**: Over the feature's ongoing implementation process, organize implementation.md by initial
  implementation and subsequent repair batches in actual order, and review-code.md
  by review rounds in actual order. Initial implementation may be grouped using
  the existing tasks. Use task or functional-area references as a secondary means
  of navigation; a separate task index is useful when needed but not mandatory
  for small features. Do not duplicate the full evidence in that index.
- **Relationships**: A repair entry explicitly names the originating review round
  and finding, the affected tasks where applicable, its verification and later
  re-review. Repair batches and review rounds are not inherently one-to-one:
  several batches may precede a round, and a retry or final complete review may
  occur without another code change. Bind review evidence to the actual code
  state instead of inferring it from sequence numbers.
- **Problem Identity**: Review finding IDs are local to one round. Identify a
  finding by its round and original finding ID. When later rounds report the same
  unresolved problem under a different ID, retain the original reference and link
  the new evidence after independent verification of that relationship. Preserve
  new findings separately. Record a repair as the cause of a new defect only when
  evidence establishes that attribution; temporal order alone is insufficient.
- **Alternatives Rejected**: Functional areas as the primary organization of
  complete review rounds; guessing relationships from matching issue numbers or
  assuming repair batch N corresponds exactly to review round N+1.
- **User Evidence**: Adoption of the chronological organization with task references,
  concrete problem links and the example covering repeated repairs and new findings.

### DEC-005: Distinguish review verdict from implementation delivery status

- **Status**: confirmed
- **Decision**: review-code.md preserves the actual verdict of each round, including
  FAIL, INCONCLUSIVE and PASS, and states whether that round is incremental or
  complete. implementation.md may display the review verdict as an attributed
  reference to the exact round and reviewed code state. Its own delivery status
  describes work in progress, incomplete or blocked delivery, or completion;
  an unattributed overall PASS must not conflate these facts. An incremental PASS
  does not establish final acceptance. A complete review PASS with incomplete
  required records still leaves implementation delivery incomplete under DEC-002.
  Repairs and later results must not overwrite earlier round verdicts.
- **User Evidence**: Adoption of the organization after discussing separate review
  and delivery states; the delivery-completeness decision was explicitly confirmed.

### DEC-006: Accumulate one continuous feature history and resume unfinished work

- **Status**: confirmed
- **Decision**: Both records accumulate the same feature's implementation and review
  history continuously. Display the current implementation status and latest review
  status at the top of their respective documents. Continue the existing history
  after an interruption, retaining earlier findings, treatment, verification and
  verdicts. A new command invocation does not reset, overwrite or create a separate
  outer execution group in the feature history. Continue review-round references
  without creating ambiguous or duplicate references to prior rounds.
- **Continuation**: Resume unfinished tasks and obligations rather than repeating
  completed implementation solely because the command is called again. Additional
  requirements, verified defects or relevant code changes can introduce corresponding
  new work; necessary re-testing or re-review is not a replay of all implementation
  tasks. Historical PASS results remain bound to their reviewed code states and do
  not establish acceptance of later changes. Updates to current status must not
  erase the underlying history.
- **Alternatives Rejected**: Replacing the previous record on each invocation;
  grouping the feature history by command invocation count; restarting completed
  tasks merely because an interrupted workflow is resumed.
- **Reason**: Command invocation boundaries do not define meaningful implementation
  phases. One continuous feature history supports both resumption and later review.
- **User Evidence**: “采纳你说的持续累积同一功能的整个过程，顶部显示当前状态 的方式”.

### DEC-007: Keep process records out of fresh code-review input

- **Status**: confirmed
- **Decision**: Do not provide the selected feature's implementation.md or
  review-code.md to fresh code reviewers, because their historical findings,
  repair claims and verdicts can bias independent judgment. The implementation
  workflow separately verifies their completeness, links and consistency with
  genuine source reports. All other selected implementation evidence continues
  through complete independent code review.
- **Publication**: Archiving only the actual review result in those records does
  not require another code review. Any other implementation change retains
  verification and re-review obligations. Record-validation failure still blocks
  complete delivery while preserving the actual code-review verdict.
- **Updates Existing Boundary**: This is a narrow exception for the two current
  feature process records to the previous all-artifacts reviewer-input rule.
  Reviewer independence, other artifact coverage and final complete acceptance
  are retained; the exception does not permit generic file exclusions.
- **Alternatives Rejected**: Supplying historical process reports to new code
  reviewers as archival data and relaxing the isolation rule.
- **User Evidence**: “采纳你的建议，确实不能把这两份文档交给新审查员，不然会出现误导的可能。”

## Out of Scope

### OUT-001: Exhaustive execution transcripts

- **Status**: confirmed
- **Statement**: Do not require a transcript of every command, minor edit, internal
  reasoning step or routine attempt. Retain key events, technical decision evidence,
  significant failures and the final result at a level useful for human review.
  The record does not replace code or Git history.
- **User Evidence**: The user selected key process plus final result and adopted the
  recommendation to record concise technical grounds rather than a full process transcript.

### OUT-002: No bulk historical reconstruction

- **Status**: confirmed
- **Statement**: Apply the new recording rules to implementation work started or
  continued after adoption. Do not require bulk backfill for previously completed
  features. Preserve available prior evidence when continuing a feature; state
  missing history explicitly instead of inventing findings, repairs or verification.
- **User Evidence**: “确认open-002和最终摘要”.

## Open Questions

None.

## Resolved Questions

### OPEN-001: History continuity across command invocations

- **Status**: resolved
- **Resolution**: DEC-006. Accumulate one continuous feature history, resume unfinished
  work and show current status at the top. The earlier proposed outer grouping by
  separate executions was not adopted. Existing command calls are not instructions
  to replay completed implementation tasks.

### OPEN-002: Historical backfill scope

- **Status**: resolved
- **Resolution**: OUT-002. Prospective recording, including continued work, with no
  mandatory bulk historical reconstruction and no invented missing evidence.

### OPEN-003: Review/archive boundary

- **Status**: resolved
- **Resolution**: DEC-007. Withhold the two current feature records from fresh
  code reviewers and validate their archival completeness and fidelity separately.

## Superseded Entries

### DEC-001: Use one standard implementation record

- **Status**: superseded
- **Decision**: Add `implementation.md` as the unified feature implementation record.
  It contains current status and final results, key implementation events,
  chronological review-and-treatment records, final verification summary and
  unresolved matters or links to existing issues. Separate `verification.md` and
  `review-implementation.md` files are not mandatory. Large supporting evidence
  may be separated when useful, while the unified record remains the readable entry.
- **Alternatives Rejected**: Mandating three separate implementation, verification
  and review documents for every feature; keeping only a final outcome summary.
- **Reason**: The needed information and its relationships justify the record;
  independent files are not required merely because the information has different types.
- **User Evidence**: “采纳建议”, accepting the single-document recommendation.
- **Replaced By**: DEC-003 and DEC-004.
- **Historical Note**: Separate formal review reports from implementation actions
  while retaining the original goals, concise verification within implementation.md,
  and avoidance of a mandatory third verification document.

## Confirmation Log

### 2026-12-10 — Record scope and organization

- **Summary Presented**: One `implementation.md` containing key implementation
  events and final results, with per-round findings, independent verification,
  repairs and evidence, refutations and maintenance dispositions, concise outcome
  and final verification. Update during work, retain interrupted progress, reuse
  existing artifacts and avoid mandatory separate verification/review files.
- **User Confirmation**: “采纳建议”.
- **Entries Confirmed**: NEED-001 through NEED-006, CON-001, DEC-001, OUT-001.
- **Final Discovery Confirmation**: Not yet requested at this topic confirmation.

### 2026-12-10 — Delivery completeness

- **Question Presented**: Whether implementation-record completeness is a delivery
  condition or best-effort auxiliary reporting.
- **User Confirmation**: Selected the delivery-condition option: retain code-review
  PASS but do not declare complete implementation delivery with a missing or
  incomplete record.
- **Entries Confirmed**: DEC-002.
- **Remaining Decisions**: OPEN-001 and OPEN-002; final summary confirmation.

### 2026-12-10 — Separate formal review evidence and chronological implementation records

- **Summary Presented**: implementation.md records actions, verification and delivery
  status; review-code.md archives each formal review round and its actual verdict.
  Organize by initial implementation, repair batches and review rounds, with explicit
  problem links and secondary task references. No one-to-one numbering assumption;
  preserve repeated-problem and newly introduced-defect distinctions. Links jump to
  sections/findings while implementation entries remain independently readable.
- **User Confirmation**: “明白，采纳你建议的这套组织方式”.
- **Entries Confirmed**: NEED-007, CON-002, DEC-003, DEC-004, DEC-005.
- **Entry Superseded**: DEC-001 by DEC-003 and DEC-004. Its original rationale and
  all unaffected needs remain preserved.
- **Remaining Decisions**: OPEN-001 and OPEN-002; final summary confirmation.

### 2026-12-10 — Continuous feature history and resumption

- **Summary Presented**: Keep the complete feature process in continuously accumulating
  implementation and review records, with current status at the top. Resume unfinished
  work after interruption; command invocation count does not divide or reset history
  or require redoing completed tasks. Preserve necessary verification and bind old
  review verdicts to their original code states.
- **User Confirmation**: “采纳你说的持续累积同一功能的整个过程，顶部显示当前状态 的方式”.
- **Entries Confirmed**: DEC-006; DEC-004's chronological organization clarified to
  cover the feature's continuous process rather than invocation groups.
- **Question Resolved**: OPEN-001. The unconfirmed execution-grouping proposal is withdrawn.
- **Remaining Decision**: OPEN-002; final summary confirmation.

### 2026-12-10 — Final requirements confirmation

- **Summary Presented**: Two feature-local records; chronological implementation,
  repair and review links; preserved key evidence; separate review and delivery
  states; complete records as a delivery condition; continuous feature history
  with current status at the top and resumption of unfinished work; no mandatory
  third verification document or exhaustive transcript; no bulk historical backfill.
- **User Confirmation**: “确认open-002和最终摘要”.
- **Entries Confirmed**: NEED-001 through NEED-007, CON-001 through CON-002,
  DEC-002 through DEC-006, OUT-001 through OUT-002.
- **Resolved Questions**: OPEN-001 and OPEN-002. No open or deferred product decisions.
- **Final Discovery Confirmation**: Complete; workflow.auto_next is true.

### 2026-12-10 — Independent review input and separate record validation

- **Summary Presented**: Preserve both human records, withhold them from new code
  reviewers, and separately check completeness, links and source-result consistency.
  Genuine result-only archival does not cause another code review; other changes
  retain review duties. Delivery requires both code-review and record obligations.
- **User Confirmation**: “采纳你的建议，确实不能把这两份文档交给新审查员，不然会出现误导的可能。”
- **Entry Confirmed**: DEC-007.
- **Question Resolved**: OPEN-003. No open decisions remain; resume auto_next from design.
