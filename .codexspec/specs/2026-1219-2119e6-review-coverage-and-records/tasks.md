# Tasks — Review coverage and records

## P1 — Discovery and repair

- [x] T1 Write failing tests in tests/test_review_code_templates.py, update templates/review-code/change-review.md and internal/command_templates/sources/implement-tasks.md, and verify the linked search and repair contract. Covers: REQ-001, REQ-002, NFR-002; Plan: P1.

  Test Scenarios
  - S01 Derive unseen combinations and valid exceptions from rule and implementation, with outcome evidence and an explicit block on material gaps.
  - S02 Relate differently named recurrences, separate lookalike causes and preserve each finding through debugging and verification.

## P2 — Impact and reuse

- [x] T2 Add failing cases to tests/test_review_code_templates.py and update templates/review-code/change-review.md. Verify the coordinator's impact calculation. Covers: REQ-003, NFR-002; Plan: P2.

  Test Scenarios
  - S03 Reuse unchanged independent coverage under one reviewer and inspect shared changes through unchanged callers.
  - S04 Retain outstanding checks, expand uncertain scope, keep full inventory and require final complete review after incremental success.

## P3 — Reports and records

- [x] T3 Add failing checks to tests/test_implementation_records.py, update the P1 sources and templates/docs/implementation-template.md and templates/docs/review-code-template.md, and check report and delivery rules. Covers: REQ-004, REQ-005, NFR-002; Plan: P3.

  Test Scenarios
  - S05 Standalone and workflow reports contain evidence in every applicable section and no local review locator. Temporary lookup stays outside delivery.
  - S06 Continue prior rounds after a handover. Detect both a complete report with a cache link and a link-free record missing the last result. Keep the verdict and exploratory read-only boundary intact.

## P4 — Distribution and behavioral acceptance

- [x] T4 After T1–T3, render via internal/command_template_fragments.py, synchronize installed copies with init and verify distribution, configuration and authored files. Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, NFR-002; Plan: P4.
- [x] T5 After T4, exercise installed commands in disposable projects and record actual outcomes in implementation.md. Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, NFR-001, NFR-002; Plan: P4.

  Test Scenarios
  - S07 Reveal one local occurrence. Score hidden siblings and correct controls, verify repairs, demonstrate independent reuse and finish with complete review.
  - S08 Reveal one shared occurrence in another project. Score unseen outcomes and valid behavior, verify repairs, inspect affected unchanged callers and finish with complete review.
  - S09 Read both records without external evidence. Check navigation, continuity and delivery failures from S06.

- [x] T6 After T5, verify targeted tests, full local suite, lint, format and distribution. Update task status and evidence before the independent feature review. Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, NFR-001, NFR-002; Plan: P4.

## Dependencies and coverage

T1–T3 share sources or tests. Apply edits in order. T4 depends on all three.
Run T5 and then T6. The implement-tasks acceptance loop follows this baseline.

| Requirement and plan | Task references |
| --- | --- |
| REQ-001, REQ-002 / P1, P4 | T1 (S01–S02), T4, T5 (S07–S08), T6 |
| REQ-003 / P2, P4 | T2 (S03–S04), T4, T5 (S07–S08), T6 |
| REQ-004, REQ-005 / P3, P4 | T3 (S05–S06), T4, T5 (S09), T6 |
| NFR-001 / P4 | T5 (S07–S09), T6 |
| NFR-002 / P1–P4 | T1–T6 (S01–S09 and deterministic checks) |

No unmapped tasks.
