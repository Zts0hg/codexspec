# Implementation plan for finished records

## Context and scope

Deliver the [design](design.md) for new and resumed work in the existing implementation
workflow. Keep code review, caching, installation and previously completed records intact.
No new dependencies or runtime tools are assumed.

## Plan-level decisions

Write regression tests first because the previous contracts check for presence of instructions
and links but accept an unedited log. Follow the constitution's renderer and installer order
so each entry is checked from its maintained source. Use the same feature checkout throughout.
A scenario walkthrough complements deterministic tests because readability requires judgment.

## Phases

### P1. Establish regressions

Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, NFR-001; Design: C1, C2, C3, D1, D2, D3

Extend `tests/test_implementation_records.py` with contrasting outcomes for S1–S7,
including a mixed report and machine response, a resumed record and a complete but
disorganized log. Demonstrate failure against the current instructions.

### P2. Update the instructions and distribute them

Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, NFR-001; Design: C1, C2, C3, D1, D2, D3

Edit the internal implement-tasks source and two document templates. Align relevant
user and maintainer guidance with final editing and evidence placement. Render commands,
then regenerate the tracked installation from the feature checkout. Inspect generated
changes and exclude unrelated drift. Leave the independent review protocol intact.

### P3. Verify and deliver

Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, NFR-001; Design: C1, C2, C3, D1, D2, D3

Exercise source and installed behavior, run applicable quality gates and the full suite,
then conduct independent review of the stable target. Finish both records and recheck
before reporting delivery. An incomplete check must remain visible.

## Verification and risks

- Check the renderer, distribution, fresh Claude/Codex/both installation, affected
  tests, lint, formatting, changed Markdown and links. Run the full suite using
  the project launcher. Reconcile S1–S7 with actual evidence.
- Compare examples against both the original review output and edited text.
  A missing unique obligation or changed historical verdict fails even if shorter.
  A lengthy genuine report remains acceptable.
- Check isolation and uninterrupted validation of raw results. Documentation
  publication cannot cover changes to any other reviewed input.

## Requirements coverage

| Specification | Design | Plan |
| --- | --- | --- |
| REQ-001 | C1, C3, D1 | P1–P3 |
| REQ-002 | C1, C2, C3, D1 | P1–P3 |
| REQ-003 | C1, C2, D2 | P1–P3 |
| REQ-004 | C1, C3, D1, D2 | P1–P3 |
| REQ-005 | C3, D1, D3 | P1–P3 |
| NFR-001 | C2, C3, D2, D3 | P1–P3 |
