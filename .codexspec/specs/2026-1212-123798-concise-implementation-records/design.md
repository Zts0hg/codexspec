# Design for finished implementation and review records

## Context

The [specification](spec.md) calls for quick capture followed by complete editorial
review. [Confirmed decisions](requirements.md) preserve the existing review protocol
and workflow. There are no additional product assumptions.

## Architecture & Components

### C1. Recording instructions and templates

Covers: REQ-001, REQ-002, REQ-003, REQ-004

The authored `internal/command_templates/sources/implement-tasks.md` defines behavior
even when document templates are unavailable. The two record templates under
`templates/docs/` guide placement and cross-references. Initial work, repairs, checks
and unresolved matters belong under their respective headings. A new event may extend
an earlier entry. An older record may contain machine blocks from earlier instructions.

### C2. Review evidence

Covers: REQ-002, REQ-003, NFR-001

The existing review protocol in `templates/review-code/change-review.md` produces a
six-section report, defect result and maintenance companion. The implementer validates
the original response before separating the report from the two machine blocks.
Each round identifies its source, scope and reviewed state. Preserve unique evidence
from components and machine data alongside the report when needed to understand the
result or next action. Missing evidence retains the existing failure and recovery rules.

### C3. Delivery check

Covers: REQ-001, REQ-002, REQ-004, REQ-005, NFR-001

The implementer owns the full read, edit and subsequent verification in the existing
Record Delivery Check. The output is the existing delivery status with check evidence.
An unresolved defect leaves delivery incomplete for both direct and auto-dev callers.
The implementer retains the real code verdict and verifies the unchanged non-record
projection before accepting record-only publication. Fresh reviewers never receive
the two selected records.

## Key Design Decisions

### D1. Separate capture and publication

Covers: REQ-001, REQ-002, REQ-004, REQ-005

Editing each event on every append would slow recovery. Append quickly as work proceeds,
then read both files end to end before completion, organize by purpose and verify the
edited pair. Preserve stable identifiers and historical facts. A controlled stop keeps
the record resumable with explicit outstanding work. Final editing requires a second
look at earlier material, even when the latest change is small.

### D2. Preserve the formal report and summarize unique evidence

Covers: REQ-003, REQ-004, NFR-001

Copying the entire response into Markdown duplicates the external store. Keeping only
a pointer loses the account when that store disappears. Preserve the actual human
report and the minimum additional facts and provenance needed for review without
cache access. On resumption, remove older machine copies only after reconciling their
unique facts and establishing that no required evidence would be lost. Preserve uncertain
sources and disclose unresolved gaps. Repository readers cannot replay an unavailable
raw response. They can still understand what happened and why.

### D3. Reuse the delivery decision

Covers: REQ-005, NFR-001

Structure alone cannot establish editorial quality. Apply explicit questions about
necessity, placement and readability alongside existing evidence checks. Instruction
and installation tests plus positive and negative walkthroughs exercise the contract.
The semantic judgment remains with the implementer. No new runtime or schema is required.

## Requirements Coverage

| Requirement | Design coverage |
| --- | --- |
| REQ-001 | C1, C3, D1 |
| REQ-002 | C1, C2, C3, D1 |
| REQ-003 | C1, C2, D2 |
| REQ-004 | C1, C3, D1, D2 |
| REQ-005 | C3, D1, D3 |
| NFR-001 | C2, C3, D2, D3 |
