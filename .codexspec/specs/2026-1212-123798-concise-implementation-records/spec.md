# Feature specification for finished implementation and review records

## Context and goals

[Confirmed requirements](requirements.md) distinguish fast capture from finished documentation.
An implementer must be able to stop and resume. A later reader must be able to explain
the delivered work, its risks and the basis for acceptance without access to a session or cache.

## Requirements and acceptance scenarios

### REQ-001 — Set the purpose of each record

Sources: NEED-001

**S1** When work begins, the guidance and both templates explain what belongs where.
An implementation entry connects a significant change or problem to its reason, disposition,
checks, outcome and open risk. The review record owns the formal report. Each links to the
relevant round, finding, treatment and subsequent review where present. A short local summary
is allowed wherever a reader needs it to understand an action.

### REQ-002 — Keep usable progress

Sources: NEED-002, NEED-003

**S2** When interrupted, leave current status, attempted work, significant failures,
evidence limitations and outstanding obligations visible. Quick notes may remain while
work is incomplete. Resumption preserves identifiers, reconciles known progress and
continues without duplicating events or fabricating a verdict. Earlier outcomes retain
their original scope and code state.

### REQ-003 — Separate formal reports from machine results

Sources: NEED-001, DEC-001, CON-001

**S3** Given a validated round, retain its actual six-section human report once, including
its findings, maintenance advice, scope, reviewed state, verification, gaps and verdict.
Keep complete machine results in external review storage. Supplement the report with
verifiable source identity and necessary unique facts from validated results or components,
including differences that affect confidence or follow-up. An embedded machine block
in the returned message belongs to the machine output. Exclude redundant component
reports, per-entry inventories, logs and command receipts from the published record.

**S4** When output is malformed or unavailable, disclose the attempt and limits.
Never derive success from prose. Cache loss must leave the history readable. Follow
existing recovery and fresh-review rules if required evidence is unavailable.

### REQ-004 — Produce a finished account

Sources: NEED-001, NEED-002, NEED-003, DEC-001

**S5** Before claiming delivery, read both documents in full, including older sections
of resumed work. Organize content under its intended headings, keep meaningful chronology
and update summaries. Consolidate repeated descriptions, remove routine actions and
unrelated cleanup, and remove transient references from editorial text. Preserve formal
reports, anchors, significant failures, decisions, treatment, evidence and historical
outcomes. Readers can trace a fix without replaying the execution log.

### REQ-005 — Verify the edited result

Sources: NEED-003, NEED-004, CON-001

**S6** A document with all fields and valid links still fails if it reads as a running log,
misplaces repairs under unresolved issues or repeats evidence without adding meaning.
Compare both finished records to genuine sources and each other. Verify structure,
readability, necessity, accuracy, continuity, summaries, links and completeness.
Repair and repeat the checks. If a gap persists, state the location, reason and needed
correction. Delivery stays incomplete even after a code PASS, including in auto-dev.

### NFR-001 — Preserve quality and independence

Sources: CON-001, NEED-004, DEC-001

**S7** Full validation of the original defect and maintenance results, isolation of fresh
reviewers, coverage, final complete review and existing rules for changes after review
remain in force. No length threshold may suppress required facts or reject useful detail.
Exercise both passing and failing examples for these rules and S1–S6.

## Constraints and decisions

The implementer owns editing and rechecking. Standalone review stays read-only.
The external store retains its current role and failure policy. Human records remain
usable without it. There are no open decisions.

## Out of scope

OUT-001 excludes bulk rewriting of completed features, changing cache policy and a new
runtime checker. New and resumed work use the existing workflow.

## Requirements traceability

| Confirmed requirement | Specification coverage |
| --- | --- |
| NEED-001 | REQ-001, REQ-003, REQ-004 |
| NEED-002 | REQ-002, REQ-004 |
| NEED-003 | REQ-002, REQ-004, REQ-005 |
| NEED-004 | REQ-005, NFR-001 |
| DEC-001 | REQ-003, REQ-004, NFR-001 |
| CON-001 | REQ-003, REQ-005, NFR-001 |
| OUT-001 | Out of scope |
