# Design Document: Implementation Records

**Related Spec**: [spec.md](spec.md)
**Confirmed Requirements**: [requirements.md](requirements.md)
**Created**: 2026-12-10
**Status**: Complete — ready for design review

## Context

The implementation workflow is agent-driven Markdown, not a task scheduler in
Python. Its existing source owns task progress, review-result validation,
independent repair and the external loop ledger. Document templates are already
installed from templates/docs/*.md by `src/codexspec/__init__.py`. New artifact
templates therefore need no new installation category or packaging allowlist.

The intended human records are durable feature artifacts, separate from the
external runtime review store. DEC-007 authorizes separate validation of the two process records while
keeping their contents out of fresh reviewer input. Every other selected file
retains complete review; the resolver manifest and defect envelope schemas remain
unchanged.

## Architecture & Components

### C1. Implementation coordinator

- **Responsibility**: Initialize or resume the two records after feature resolution;
  preserve history, reconcile tasks with actual evidence, append significant work
  and review events, maintain current summaries and enforce delivery completeness.
- **Source**: internal/command_templates/sources/implement-tasks.md.
- **Interface**: Existing feature/task arguments and existing review invocation.
  State is expressed in the feature Markdown records plus the existing external
  runtime ledger, each retaining its separate purpose.
- **Covers**: REQ-001 through REQ-014, NFR-001, NFR-002.

### C2. Human record templates

- **Responsibility**: Provide a small, readable baseline and embedded authoring
  guidance for consistent evidence, statuses and cross-references.
- **Sources**: New templates/docs/implementation-template.md and
  templates/docs/review-code-template.md. The existing docs-copy installation
  path exposes them under .codexspec/templates/docs/.
- **Interface**: implementation.md uses current status, initial implementation,
  repair/event sections, final verification and unresolved matters. review-code.md
  uses current review summary and monotonically identified round sections with
  actual formal reports. Unknown/unperformed work remains explicit.
- **Covers**: REQ-001, REQ-003 through REQ-010, REQ-013, REQ-014, NFR-001.

### C3. Review and record-delivery boundary

- **Responsibility**: Preserve exact review identity, independent judgment and
  truthful archive publication while preventing record writes from asserting
  acceptance of other unreviewed changes.
- **Existing sources**: templates/review-code/change-review.md and
  internal/command_templates/sources/implement-tasks.md.
- **Interface**: Decision D3 below. A formal review result and complete
  implementation delivery must remain separate. No new review command is needed.
- **Covers**: REQ-005, REQ-009, REQ-011 through REQ-013, NFR-002.

### C4. Distribution, documentation and verification

- **Responsibility**: Render the complete command, regenerate supported host
  entries through existing installation, verify installed templates and document
  the new artifacts and delivery semantics.
- **Surfaces**: Existing command renderer, installer tests, review/SDD contract
  tests, README.md and applicable user-guide documentation. Any additional
  runtime validation helper would require explicit design justification before
  adding installation work.
- **Covers**: REQ-001, REQ-008, REQ-011, REQ-013, NFR-001, NFR-002.

## Key Design Decisions

### D1. Reuse agent workflow and existing document-template distribution

- **Context**: The requested behavior is recording existing workflow events.
  The existing installation copies all Markdown document templates.
- **Decision**: Extend the authored implementation workflow and supply two document
  templates; use normal source rendering and init for derived host copies.
- **Alternatives**: A new public recording command or independent execution engine
  adds a separate entry point without serving a confirmed need.
- **Trade-offs**: Semantic recording and completeness remain agent responsibilities,
  consistent with the surrounding SDD stages.
- **Covers**: REQ-001, REQ-010, REQ-013, NFR-001, NFR-002.

### D2. Continuous identifiers and explicit event relationships

- **Context**: Review-local finding IDs and command invocation counts do not
  uniquely identify a feature's accumulated problems.
- **Decision**: Recover the existing maximum round and record identifiers before
  appending. Use stable explicit Markdown anchors for rounds, review-local
  findings and implementation events. Link origin, repair and later verification;
  keep descriptive summaries readable alongside the links. Do not renumber
  historical records. Resuming one event updates its known progress; it does not
  duplicate an already archived round.
- **Alternatives**: Grouping by invocation or partitioning formal review rounds
  by functional area contradicts the confirmed organization.
- **Trade-offs**: More history increases file length; top summaries and optional
  task indexes provide navigation without erasing evidence.
- **Covers**: REQ-002 through REQ-004, REQ-006 through REQ-008, REQ-010, REQ-014.

### D3. Separate process-record validation and code-review evidence

- **Context**: Confirmed DEC-007 withholds the two process records from fresh
  reviewers and permits genuine result-only publication without another code review.
- **Decision**: The coordinator identifies only the resolved current feature's
  implementation.md and review-code.md, after real-path/type validation. Keep
  their path descriptors in full inventory accounting with an explicit separate
  validation disposition; do not send content, diff, excerpts or search results
  to primary or specialist reviewers. Filter only this documented pair from
  the fresh review evidence view, not from repository history or source manifests.
  Templates, authoritative artifacts, other features and renamed code are not
  eligible merely because a basename matches. Refuse unsafe redirected records.
- **Identity**: Compute a domain-separated code-review fingerprint from the
  validated manifest's non-record projection plus all non-record selected bytes,
  modes/statuses/old paths and established repository/ref context. Remove the two
  record entries and their derived counts from digest input; recompute digest
  counts over retained entries. Disclose the projection rule and exact withheld
  paths in Scope; retain full inventory counts in the result and store. Keep
  separate before/after digests for record publication. Older cache results
  without the same projection identity cannot be reused incrementally.
- **Isolation**: Fresh reviewers receive only the projected evidence view and
  non-narrative withheld-path descriptors. Exclude these paths from recursive
  reads, broad diffs, search output and mirror evidence. If separation cannot be
  maintained, stop INCONCLUSIVE instead of pretending isolation. Do not derive
  neutral follow-up from unvalidated archive prose or pass old success claims.
- **Publication**: Freeze the non-record state for review. Archive the returned
  human report and target-bound result evidence, checking fidelity before updating
  current summaries. After publication compare the non-record state again using
  the same projection. Any non-record change invalidates readiness and requires
  verification/re-review; record-only changes require archival checks, not code
  re-review. No old verdict is relabeled as applying to a different code state.
- **Delivery checks**: The implementer checks report fidelity, unique round and
  event anchors, cross-file links, findings and maintenance dispositions,
  verification attribution, retained prior content, unresolved work and summary
  consistency. Report unavailable evidence honestly; unresolved recording failure
  blocks delivery without forging a defect-gate failure. Existing pre-adoption
  gaps are disclosed, not fabricated or counted as newly omitted records.
- **Alternatives**: Letting fresh reviewers read old conclusions was rejected by
  the user. A generic ignore switch would broaden the authorized exception.
- **Trade-offs**: Code verdict and archival checks have different authority;
  both are necessary for delivery. These remain explicit agent instructions,
  following existing workflow patterns rather than adding a second review engine.
- **Covers**: REQ-005, REQ-008, REQ-009, REQ-011 through REQ-014, NFR-002.

### D4. Separate delivery completion from formal defect verdict

- **Context**: Record failure must block delivery without inventing a code defect.
- **Decision**: Keep the validated formal verdict unchanged. The coordinator
  separately checks recording obligations and reports the exact missing content,
  links or unavailable source evidence. A final summary cannot claim completion
  while those obligations remain open.
- **Trade-offs**: A code PASS can coexist with incomplete delivery; both facts
  must be visible rather than collapsed into one label.
- **Covers**: REQ-003, REQ-005, REQ-009, REQ-011, REQ-013.

## Data and Document Relationships

| Record | Identity and relationships | Required evidence | Covers |
|---|---|---|---|
| Implementation event or repair | Stable feature-local anchor; affected tasks; originating round/finding; later re-review | Actual change, technical basis, applicable checks and outcomes | REQ-004, REQ-006, REQ-008 |
| Review round | Stable continuous round identity; scope kind; actual reviewed state | Actual report and supported verdict, findings, maintenance, coverage and gaps | REQ-003, REQ-005, REQ-009 |
| Finding reference | Round plus original local finding ID | Independent association before linking a repeated problem | REQ-007 |
| Current summary | Links to current work and exact latest applicable review | Delivery status distinct from review verdict; reasons for pending work | REQ-003, REQ-011 |
| Historical gap | Explicit adoption or interruption boundary | Available facts and missing evidence, no invented outcome | REQ-010, REQ-014 |

D3 defines the evidence projection and publication checks. The existing resolver
and schema-v3 defect envelope are unchanged; Scope describes the archive boundary
and the implementation delivery summary reports separate record-check outcomes.

## Requirements Coverage

| Requirement | Design coverage |
|---|---|
| REQ-001 | C1, C2, D1 |
| REQ-002 | C1, D2 |
| REQ-003 | C2, D2, D4 |
| REQ-004 | C1, C2, D2 |
| REQ-005 | C1, C3, D3, D4 |
| REQ-006 | C1, C2, D2 |
| REQ-007 | C1, D2 |
| REQ-008 | C2, C4, D2 |
| REQ-009 | C1, C2, C3, D4 |
| REQ-010 | C1, C2, D1, D2 |
| REQ-011 | C1, C3, D3, D4 |
| REQ-012 | C3, D3 |
| REQ-013 | C1, C2, C3, D3, D4 |
| REQ-014 | C1, C2, D2 |
| NFR-001 | C1, C2, C4, D1 |
| NFR-002 | C3, C4, D3 |
