# Feature Specification — Review coverage and records

## Context and goals

[Confirmed requirements](requirements.md) describe two different ways to waste
a review round. An undiscovered sibling failure causes another repair. A repair
to one behavior can also trigger redundant inspection of unrelated behavior.
Readers need to understand all rounds after the original working files disappear.

## User stories and acceptance criteria

### REQ-001 — Find other ways to violate the same rule

Sources: NEED-001, DEC-001, CON-001

Given a defect, a reviewer derives the expected rule from project evidence,
then follows actual inputs, decisions, other entry points, equivalent code and
callers to observable outcomes. Record the relevant combinations checked,
expected and observed results, supporting evidence, failures and unknowns.
For three exclusive inputs a defect involving A must prompt examination of
B with C in the same round. A permitted override must remain valid. An
unverified material case blocks a pass. Stay within the change and its effects.

### REQ-002 — Repair by cause across rounds

Sources: NEED-002, CON-001

An implementer independently reproduces or traces each report to a concrete
decision, state transition or data flow. Compare with earlier causes even when
titles differ. On recurrence use systematic debugging for all known instances,
check for additional affected paths, repair the cause and run regression checks.
Separate similar symptoms with different causes. Preserve each finding's identity,
reasoning, disposition and pending checks through later verification.

### REQ-003 — Recheck the impact of repairs

Sources: NEED-003, DEC-002, CON-001

Keep a full inventory. Reinspect changes, affected behaviors, unchanged affected
callers and outstanding checks. Reuse demonstrably unchanged independent evidence
even under the same reviewer. Identify fresh and reused work, justify expansion
when uncertain and allow full inspection when needed. After incremental success
require a fresh independent complete review. A new failure reopens the existing
repair sequence.

### REQ-004 — Deliver a portable formal review

Sources: NEED-004, DEC-003

Standalone and workflow reports identify the version, scope, verdict, findings,
evidence, checks, outcomes, limitations and applicable coverage, maintenance and
follow-up directly. Omit review-cache paths and links throughout the report and
feature documents. Project references are permitted. A fingerprint alone cannot
explain the result. Raw evidence may remain external. Any temporary lookup file
stays separate and uncommitted. Its owner removes it when no longer needed,
preserving historical and in-use evidence.

### REQ-005 — Continue acceptance through handovers

Sources: NEED-005, NEED-004, OUT-001

For the active feature, implement-tasks keeps each original formal round in
review-code.md and the dispositions, changes, checks and confirming reviews in
implementation.md. Maintain reciprocal project links and current summaries.
Retain failures and the actual final result for the reviewed version across
commits, pull requests, pauses and new conversations. Ordinary exploratory
reviews are read-only. With external storage unavailable, reject incomplete
history, broken links or any retained cache locator as a delivery failure.
Preserve the actual review verdict separately.

### NFR-001 — Verify discovery and reuse with real executions

Sources: DEC-001, DEC-002, CON-001

Run the commands on varied independent examples with hidden same-cause failures
and valid controls. Reveal one occurrence per example and keep the answer key
outside reviewer input. Record actual discoveries, misses, false positives and
verified repairs. Demonstrate both local reuse and shared impact on unchanged
callers from actual inspection evidence and confirm complete final reviews.
Prewritten responses and labels alone cannot satisfy acceptance.

### NFR-002 — Preserve existing gates

Sources: CON-001, OUT-001

Apply across projects, languages and rules. Preserve required project checks,
verification, independence, handling of every admitted priority, automatic
maintenance and complete final review even when prior coverage is reused.

## Constraints and decisions

The rules follow the project being reviewed. Discovery is evaluated through
behavior. No particular new program is required. Runtime lookup is optional.

## Out of scope

Changes to cleanup or permissions, a round limit, a new review category for
resumption, special upgrades and bulk migration of completed features.

## Open questions

None.

## Requirements traceability

| Confirmed entry | Coverage |
| --- | --- |
| NEED-001 | REQ-001 |
| NEED-002 | REQ-002 |
| NEED-003 | REQ-003 |
| NEED-004 | REQ-004, REQ-005 |
| NEED-005 | REQ-005 |
| DEC-001 | REQ-001, NFR-001 |
| DEC-002 | REQ-003, NFR-001 |
| DEC-003 | REQ-004 |
| CON-001 | REQ-001 through REQ-003, NFR-001, NFR-002 |
| OUT-001 | REQ-005, NFR-002, Out of scope |
