# Implementation plan for clear first questions

## Context and goals

Deliver [the design](design.md) for first questions and confirmation summaries across existing commands. Keep the existing workflow, packaging, configuration and permissions. Exclude additional runtime interaction, collection, scoring and recovery.

## Plan-level decisions

Define examples and criteria before editing the shared text so the acceptance distinctions stay independent of the final phrasing. Exercise the installer from the selected checkout after rendering to avoid stale global templates. Both choices add a small verification step while keeping distribution unchanged.

Covers: REQ-003, REQ-004, REQ-005, NFR-001; Design: D2, D3.

## Implementation phases

### P1 — Establish the checks

Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, NFR-001; Design: D2, D3.

Create separate scenario and reviewer files under `internal/references/`. Add template contract tests for the shared instructions and their presence in the distribution. Run them before the edit and verify the missing guidance accounts for the failure.

### P2 — Revise and distribute the instructions

Covers: REQ-001, REQ-002, REQ-003, REQ-004, NFR-001; Design: D1, D2.

Edit the shared fragment. Render the full command templates and use the project installer to refresh both hosts and the manifest. Inspect the diff for changes outside the standard and preserve authored records.

### P3 — Verify propagation and reader understanding

Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, NFR-001; Design: D2, D3.

Run distribution checks, relevant pytest suites, lint and a fresh installation on both hosts. Compare the first wording for each scenario with its earlier counterpart using only what the user sees. Record evidence against the independent criteria and any limitations. Complete the required feature review.

## Risks and trade-offs

A passing template test cannot prove the question is clear. Use case-specific judgments to detect missing implications. Keep the scenarios free of identifiers and the answer key out of the input. The compact shared instructions must leave machine output contracts and non-interactive commands intact.

## Requirements coverage

| Requirement | Design component | Plan coverage |
| --- | --- | --- |
| REQ-001 | D1, D2, D3 | P1, P2, P3 |
| REQ-002 | D1, D2, D3 | P1, P2, P3 |
| REQ-003 | D1, D2, D3 | P1, P2, P3 |
| REQ-004 | D1, D2, D3 | P1, P2, P3 |
| REQ-005 | D3 | P1, P3 |
| NFR-001 | D1, D2 | P1, P2, P3 |
