# Tasks for finished records

## P1. Establish regressions

- [x] T01. Add regression cases in `tests/test_implementation_records.py` and demonstrate
  that the old instructions fail the new expectations. No prerequisites.
  Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, NFR-001; Plan: P1.

  **Test Scenarios**

  - S1. New work has distinct record purposes and stable treatment links with readable context.
  - S2. A stop preserves real failures and pending work. Resumption keeps IDs and avoids duplicate attempts.
  - S3. A formal report followed by machine data retains the six sections, source and unique facts,
    excluding duplicate component output and machine payloads.
  - S4. Missing cache leaves a readable record. Malformed results cannot supply a verdict or a reusable baseline.
  - S5. A resumed multi-round history is edited in full. Preserve earlier failures and later resolutions.
  - S6. A link-valid log with misplaced entries fails. Correct, recheck and block delivery on a remaining gap.
  - S7. A long necessary report is valid. A short record missing unique evidence fails.
    Code verdict, isolation, strict machine validation and delivery remain separate.

## P2. Update and distribute

- [x] T02. After T01, align `internal/command_templates/sources/implement-tasks.md`,
  `templates/docs/implementation-template.md` and `templates/docs/review-code-template.md`.
  Verify the capture, evidence and editing guidance together against S1–S7 and review
  the unchanged original review and auto-dev interfaces.
  Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, NFR-001; Plan: P2.
- [x] T03. After T02, align `README.md`, applicable command and workflow guidance in
  `docs/en/user-guide/` and `CLAUDE.md`. Render with `internal/command_template_fragments.py`
  and regenerate both installations using project init. Check output scope and run
  distribution and installation tests.
  Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, NFR-001; Plan: P2.

## P3. Verify

- [x] T04. After T03, verify the feature checkout using affected tests, lint, formatting,
  Markdown and link checks, S1–S7 walkthroughs and the full project suite. Record actual
  results in `implementation.md`. Independent review and full record editing follow
  the green baseline as separate delivery obligations.
  Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, NFR-001; Plan: P3.

## Coverage

| Specification | Plan | Tasks | T01 scenarios |
| --- | --- | --- | --- |
| REQ-001 | P1–P3 | T01–T04 | S1 |
| REQ-002 | P1–P3 | T01–T04 | S2 |
| REQ-003 | P1–P3 | T01–T04 | S3, S4 |
| REQ-004 | P1–P3 | T01–T04 | S5 |
| REQ-005 | P1–P3 | T01–T04 | S6 |
| NFR-001 | P1–P3 | T01–T04 | S7 |

No unmapped tasks. T02–T04 are documentation, distribution and verification work.
