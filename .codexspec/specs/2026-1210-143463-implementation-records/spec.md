# Feature Specification: Implementation Records

## Context and Goals

implement-tasks already performs implementation, verification and independent
review, but its standard outputs do not provide connected, durable human records
of those activities in the feature directory. Runtime review caches serve
execution and may be absent on another machine.

Provide two readable artifacts alongside tasks.md: implementation.md for work and
treatment, and review-code.md for formal review evidence. Preserve the same
feature's history across continuation, show current status prominently and
require complete records for complete delivery. The code-review verdict remains
a separate fact.

## User Scenarios

1. A maintainer reads the current status, follows a repair to the finding that
   motivated it, and checks the later independent re-review.
2. An implementer resumes interrupted work without replaying completed tasks,
   clearing prior rounds or assigning colliding references.
3. A reviewer distinguishes a historical failed round, a locally passing repair,
   an incremental PASS, a complete PASS and actual complete delivery.
4. A feature adopted mid-development records subsequent work with explicit
   historical evidence gaps rather than fabricated retrospective events.

## Functional Requirements

### REQ-001: Two artifacts with distinct responsibilities

**Sources: NEED-001, NEED-006, DEC-003, CON-001**

The selected feature directory contains implementation.md and review-code.md.
The former records significant implementation actions, verified treatment,
verification, current delivery status and unresolved matters. The latter archives
formal review rounds, including scope, code-state identity, findings, maintenance
suggestions, evidence, follow-up and verdict. Keep verification within these
roles; a separate verification.md is not mandatory. Existing tasks and issues
retain their responsibilities and may be linked.

Acceptance: a completed feature can be understood from these artifacts and linked
repository evidence without the original conversation or a machine-local cache.

### REQ-002: One continuous feature history

**Sources: NEED-005, DEC-006**

Accumulate records for the feature rather than command invocations. Resume
unfinished work using available artifacts, current code and verified evidence.
Do not reset files, restart round numbering or create an outer invocation grouping
merely because the command is called again. Preserve prior findings, significant
attempts and results. Do not repeat completed implementation solely on re-entry;
new requirements, verified defects or changed code can create new work and
necessary re-verification.

Acceptance: interruption after repairing one of two findings preserves that repair
and resumes the other; prior references still resolve after continuation.

### REQ-003: Current status at the top

**Sources: NEED-006, DEC-005, DEC-006**

implementation.md begins with current delivery status, relevant outstanding work,
and attributed verification/review results. review-code.md begins with a current
review summary identifying the round, scope kind and reviewed state. If no review
has occurred or a required result is unavailable, say so; do not invent a verdict.
An old result remains historical when later evidence no longer matches its state.

Acceptance: a complete review PASS can be shown beside incomplete delivery, with
the specific missing recording obligation named.

### REQ-004: Chronological organization with task references

**Sources: NEED-002, DEC-004**

Order initial implementation and subsequent repair batches by actual progress.
Order formal review rounds by their actual occurrence. Initial implementation can
use existing task groups; affected task or functional-area references provide a
secondary navigation path. An optional concise index contains links, not duplicate
full evidence. Never imply a one-to-one relationship between batches and rounds.

Acceptance: two repair batches before one round, or two rounds with no intervening
code change, remain unambiguous.

### REQ-005: Preserve formal review results

**Sources: NEED-002, NEED-003, CON-002, DEC-003, DEC-005**

Archive actual review-code output through the implementation workflow. Preserve
each round's actual report and supported verdict, scope, reviewed state and
evidence. Retain earlier failures after repairs. The implementer must not rewrite
a reviewer's conclusion, turn malformed output into PASS or claim a missing
review completed. A retry after unavailable or interrupted review preserves the
attempt and its known failure without manufacturing a formal result.

Acceptance: a failed first round remains FAIL after a later PASS; each result
is attributable to its actual review input.

### REQ-006: Problem verification and repair evidence

**Sources: NEED-002, NEED-003, NEED-004**

For every reported problem, retain a readable summary, originating identity,
trigger/impact and location or link to the full formal evidence, independent
verification, actual treatment and concise technical basis, relevant checks and
outcomes, and later re-review/current disposition. Preserve significant failed
repairs and regressions that explain the solution. Record refutations with
evidence, pending user decisions and unresolved work. Separate maintenance advice
and its applied, reported-only or refuted/inapplicable disposition from defects.

Acceptance: a reader can distinguish verified defect repair, refuted report,
unresolved defect and an unapplied nonmandatory maintenance suggestion.

### REQ-007: Stable cross-round problem references

**Sources: NEED-007, DEC-004, DEC-006**

A finding is identified by its review round and original review-local ID.
Connect repeated reports under new IDs only after independently verifying the
relationship. Preserve the original identity and link new evidence. Distinguish
new problems from unresolved ones; attribute a regression to a repair only with
evidence. Do not derive identity solely from matching IDs, titles or timing.

Acceptance: R1/F-001 and R2/F-001 can be different problems, while R2/F-003 can
reference the continuing R1/F-002 problem without renaming either source.

### REQ-008: Usable cross-document links

**Sources: NEED-007, DEC-004**

Provide relative Markdown links to stable round and finding sections and later
re-review evidence. Related implementation and review records must be traceable
in both directions. Link to a section within review-code.md rather than requiring
one file per round. Implementation entries retain sufficient summary, action and
outcome to be read without repeated navigation. Added records must not break
existing links.

Acceptance: following a repair's origin reaches the exact finding; following its
later verification reaches the proper round, even after more rounds are appended.

### REQ-009: Actual verification and feature-level coverage

**Sources: NEED-004, NEED-006, CON-001**

Record repair-local checks and a final feature-level verification summary:
executed commands or applicable deterministic checks, actual results, relevant
scenario-to-test evidence, skipped/unavailable checks and reasons, and the code
state to which those facts apply. Link existing detailed evidence instead of
duplicating it unnecessarily. Do not present planned work, skipped tests or a
local success as executed complete-feature verification.

Acceptance: a partial rerun is labeled as such and cannot silently replace a
failed or interrupted complete run with a success claim.

### REQ-010: Event-time persistence and interrupted progress

**Sources: NEED-005, DEC-006**

Update records at significant implementation, review, repair, verification and
blocking events, then reconcile current summaries. Do not defer all documentation
until successful completion. On a controlled stop, preserve the last established
state and remaining work. On abrupt interruption, continue from the last saved
evidence and disclose any missing information rather than inventing events.

Acceptance: interruption between repair and re-review shows the repair's actual
verification and a pending independent review, not a resolved finding.

### REQ-011: Separate review verdict and complete delivery

**Sources: DEC-002, DEC-005**

Preserve PASS/FAIL/INCONCLUSIVE as the actual review verdict. Attribute any displayed
verdict in implementation.md to its round, scope and code state. An incremental
PASS is not final acceptance. Complete delivery requires the existing complete
independent review and verification obligations plus complete, consistent,
readable and connected required records. Missing content, unresolved recording
failure or broken required links prevents declaring delivery complete; it does
not manufacture a code defect or rewrite an otherwise valid review PASS.

Acceptance: code PASS with a missing repair entry remains incomplete delivery;
after the entry is restored from genuine evidence and validated, that recording
failure is resolved without pretending the code was repaired.

### REQ-012: Truthful reviewed-state and history handling

**Sources: CON-002, DEC-005, DEC-006, DEC-007, NEED-004**

Bind verdicts to the actual reviewed state. Publishing a result is not proof
that later implementation changes were reviewed. Preserve independent reviewers'
existing context isolation and neutral follow-up rules; human-readable archives
do not authorize supplying prior correctness conclusions or repair-success claims.
Do not provide the selected feature's implementation.md or review-code.md to
fresh code reviewers, including through raw diffs, searches or mirrored evidence.
The implementation workflow separately validates those two records' completeness,
links and fidelity to genuine source reports. All other selected evidence retains
complete independent review. Publishing only genuine results in the two records
does not require another code review; any other change retains review obligations.
Record-validation failure blocks complete delivery without changing the actual
review verdict. This is a narrow exception, not a generic path-exclusion mechanism.
Do not replace the external runtime store or introduce a new review command.

Acceptance: later code edits cannot inherit an earlier PASS merely because a
current-summary field still contains it; old findings do not become instructions
to a fresh reviewer.

### REQ-013: Safe continuation and recording failure

**Sources: NEED-005, DEC-002, DEC-006, CON-001**

Read existing feature records before adding to them. Preserve known history and
user-authored content. When records cannot be safely read, written or reconciled,
state the affected file/content and correction needed, retain available evidence,
and leave delivery incomplete. Do not erase or replace a problematic existing
record merely to obtain a successful write.

Acceptance: an unreadable existing record is reported as a recording blocker;
available code-review outcomes remain accurately attributed.

### REQ-014: Prospective adoption without invented history

**Sources: OUT-002, NEED-005, DEC-006**

Apply recording to work started or continued under the new workflow. Do not
require bulk reconstruction of completed features. When continuing older work,
preserve available evidence, state missing historical context and record actual
new work. Absence of pre-adoption evidence is not permission to fabricate it.

Acceptance: an older incomplete feature resumes with a disclosed historical gap,
not invented review rounds or a mandatory replay of completed tasks.

## Non-Functional Requirements

### NFR-001: Proportionate human-readable records

**Sources: NEED-006, CON-001, OUT-001, DEC-003, DEC-004**

Use the configured document language and familiar terms. Capture key facts and
technical evidence, not exhaustive commands, routine edits or reasoning
transcripts. Reuse existing authority and task identifiers. Requirements/design
changes remain in their authoritative artifacts. Keep information readable without
depending on machine-local cache paths.

### NFR-002: Existing independent review remains authoritative

**Sources: CON-002, DEC-005**

Archival organization must not weaken finding admission, required independent
review, deterministic verification, complete final acceptance or existing
configuration-controlled maintenance. Archival summaries never override validated
formal results. Both supported hosts and auto-dev handoffs retain these semantics.

## Out of Scope

- Bulk retrospective reconstruction of completed features (OUT-002).
- Exhaustive operation or reasoning transcripts (OUT-001).
- Mandatory third verification document, per-round files or a new review command
  (DEC-003, CON-002).
- Replacing code/Git history, authoritative requirements/design, tasks or issues
  with these records (CON-001, OUT-001).
- Replaying completed implementation because a command was invoked again (DEC-006).

## Requirements Traceability

| Confirmed entry | Specification coverage |
|---|---|
| NEED-001 | REQ-001, REQ-004 |
| NEED-002 | REQ-004 through REQ-007 |
| NEED-003 | REQ-005, REQ-006 |
| NEED-004 | REQ-006, REQ-009, REQ-012 |
| NEED-005 | REQ-002, REQ-010, REQ-013, REQ-014 |
| NEED-006 | REQ-001, REQ-003, REQ-009, NFR-001 |
| NEED-007 | REQ-007, REQ-008 |
| CON-001 | REQ-001, REQ-009, REQ-013, NFR-001, exclusions |
| CON-002 | REQ-005, REQ-012, NFR-002, exclusions |
| DEC-002 | REQ-011, REQ-013 |
| DEC-003 | REQ-001, REQ-005, NFR-001, exclusions |
| DEC-004 | REQ-004, REQ-007, REQ-008, NFR-001 |
| DEC-005 | REQ-003, REQ-005, REQ-011, REQ-012, NFR-002 |
| DEC-006 | REQ-002 through REQ-004, REQ-007, REQ-010, REQ-012 through REQ-014 |
| DEC-007 | REQ-011, REQ-012, NFR-002 |
| OUT-001 | NFR-001, exclusions |
| OUT-002 | REQ-014, exclusions |

## Open Questions

None. The design-stage boundary question is resolved by DEC-007.
