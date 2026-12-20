# Design document — Review coverage and records

## Context

[Spec](spec.md) requires better discovery, narrower reinspection where justified
and readable handovers. The commands already separate the coordinator, an
isolated reviewer, the repair caller and an external evidence store.

## Architecture & Components

### D1 — Discovery and repair

Covers: REQ-001, REQ-002, NFR-002

The change-review protocol derives cases both from the rule and from the code.
Vary or remove the reported trigger. Compare those cases against entry points,
alternative implementations and actual consumers. Follow interactions to the
observable effect. Use controls for valid exceptions. Reconcile both sets and
expand on new evidence until no relevant path remains unidentified. Keep
unverified cases explicit. Use the existing contract, partition, variant search
and follow-up records. A search groups proven occurrences by faulty decision
and preserves finding IDs. The implementer builds an independent explanation,
compares across rounds and invokes the existing debugging discipline on recurrence.

### D2 — Incremental coordinator

Covers: REQ-003, NFR-002

Separate partition identity from reviewer assignment. Group independently
changeable behaviors and map entries to all relevant contracts. Retain evidence
of dependencies, including unchanged callers. Compare both versions, extend
impact through shared producers, consumers and outstanding work, and validate
independence before reuse. Explain expansion or complete fallback. The fresh
reviewer receives neutral obligations and raw evidence. The coordinator alone
reconciles carried work and fresh results. Full verification and the independent
final complete round remain mandatory.

### D3 — Report producer and acceptance writer

Covers: REQ-004, REQ-005, NFR-002

The six-section report carries the reviewed state and substantive evidence.
Use project-relative references and logical execution locations. Keep machine
locators in runtime coordination only. The caller appends portable human reports,
links decisions and verification across both records and reconciles summaries
against the entire active history on resume. Preserve substantive historical text
when removing old locators. Mark unavailable facts and delivery gaps explicitly.
Verify both content and portability with no external storage. The defect verdict
remains a separate fact.

### D4 — Development evaluation

Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, NFR-001, NFR-002

Development-only examples separate project evidence from withheld expectations.
Run installed instructions on independent projects, follow repairs with
incremental and complete review, and check discoveries, valid controls, actual
reads, dispositions and regression outcomes. Inspect records independently.
Use deterministic tests to guard the shipped instructions and delivery boundaries.

## Key Design Decisions

### Decision 1 — Keep the schema and reviewer topology

Covers: REQ-001, REQ-002, REQ-003, NFR-002

Schema 3 already supports many partitions per owner and multiple findings per
cause. Reuse it with concrete case evidence and dependency reasoning. A count of
declared checks cannot expose an omitted case. This leaves semantic judgment
with reviewers and makes live evaluation necessary.

### Decision 2 — Separate lookup from delivery at the source

Covers: REQ-004, REQ-005

Verbatim copying previously propagated a mandatory local path. Produce portable
text once and use the existing runtime store and fingerprint for lookup. No new
index is necessary. This keeps standalone and archived reports consistent but
requires checking every section and prior active rounds at handover.

### Decision 3 — Observe the workflow on withheld cases

Covers: REQ-001, REQ-003, NFR-001

Use temporary projects and external scoring notes. Record observed behavior and
misses in the feature record. Live results cost more than template tests and
remain evidence about the exercised cases only.

## Requirements Coverage

| Requirement | Design reference |
| --- | --- |
| REQ-001 | D1, D4, decisions 1 and 3 |
| REQ-002 | D1, D4, decision 1 |
| REQ-003 | D2, D4, decisions 1 and 3 |
| REQ-004 | D3, D4, decision 2 |
| REQ-005 | D3, D4, decision 2 |
| NFR-001 | D4, decision 3 |
| NFR-002 | D1–D4, decision 1 |
