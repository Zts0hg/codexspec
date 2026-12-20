# Tasks for clear first questions

## P1 — Establish the checks

- [x] T1. Save de-identified inputs in `internal/references/expression-cases.md` and review criteria in `internal/references/expression-checks.md`. Verify matching IDs and that inputs contain neither the answer key nor private records. No dependencies.
  Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005; Plan: P1.
- [x] T2. Add regression tests in `tests/test_expression_standard.py` and run them against the previous standard. Verify the initial failures concern missing instructions. No dependencies.
  Covers: REQ-001, REQ-002, REQ-003, REQ-004, NFR-001; Plan: P1.

### Test Scenarios for T2

- TS-01. Check that each distributed command carries the shared standard once. A missing or stale copy fails.
- TS-02. Check that the fragment includes concrete instructions about context, choices, first wording and confirmation. The previous general terms alone are insufficient.

## P2 — Revise and distribute

- [x] T3. After T1 and T2, revise `internal/command_templates/fragments/expression-standard.md` and check the question and summary instructions against the cases.
  Covers: REQ-001, REQ-002, REQ-003, REQ-004, NFR-001; Plan: P2.
- [x] T4. After T3, regenerate `templates/commands/`, `.claude/commands/codexspec/`, `.agents/skills/` and `.codexspec/installation.json` through the renderer and installer. Verify the generated diff.
  Covers: REQ-001, REQ-002, REQ-003, REQ-004, NFR-001; Plan: P2.

### Test Scenarios for T3

- TS-03. An example does not create a new requirement. Separate choices and prerequisites. Retain required authorization.
- TS-04. Explain which program acts, on which files, why it fails and what decision follows.
- TS-05. Keep a straightforward question brief and compare confusing options under identical conditions, including limits and trade-offs.
- TS-06. Preserve conditions, exceptions and decision status in a standalone confirmation summary.

### Test Scenarios for T4

- TS-07. Verify synchronized templates and both installed forms, unchanged command-specific text and manifest consistency.
- TS-08. Check distribution rejects drift and a fresh installation contains complete commands without maintainer cases.

## P3 — Verify the feature

- [x] T5. After T4, record before/after wording and reasons in `expression-comparison.md` in this feature. Run focused pytest, distribution validation, a fresh installation and lint. Record results in `implementation.md` and complete the independent feature review in `review-code.md`.
  Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, NFR-001; Plan: P3.

## Coverage

| Requirement / plan | Tasks | Checks |
| --- | --- | --- |
| REQ-001 / P1–P3 | T1–T5 | TS-01, TS-03, TS-07 |
| REQ-002 / P1–P3 | T1–T5 | TS-02, TS-04, TS-07 |
| REQ-003 / P1–P3 | T1–T5 | TS-02, TS-05, TS-07 |
| REQ-004 / P1–P3 | T1–T5 | TS-02, TS-06, TS-07 |
| REQ-005 / P1, P3 | T1, T5 | Paired inputs and criteria, comparison evidence |
| NFR-001 / P1–P3 | T2–T5 | TS-01, TS-05, TS-07, TS-08 |

No unmapped tasks. T5 verifies TS-01 through TS-08 using the final outputs.
