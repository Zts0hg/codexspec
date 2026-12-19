# Implementation plan — Review coverage and records

## Context and goals

Deliver [D1–D4](design.md) for [the seven requirements](spec.md). Keep the
existing workflow, review schema, verification obligations and authorization.
Exclude cleanup changes, round caps, upgrades and bulk migration.

## Plan-level decisions

Use the existing pytest and template distribution checks before live exercises.
These give fast feedback on drift but cannot measure discovery. Run installed
commands in disposable repositories to keep answer keys and repair context out
of independent review. This adds host time and avoids user-project changes.

## Implementation phases

### P1 — Discovery and repair

Covers: REQ-001, REQ-002, NFR-002; Design: D1, D4

Write failing contract checks in tests/test_review_code_templates.py. Update
templates/review-code/change-review.md and the implement-tasks source under
internal/command_templates/sources/. Check the search field types against
tests/evals/review_code/run_eval.py and the existing repair and escalation rules.

### P2 — Impact and reuse

Covers: REQ-003, NFR-002; Design: D2, D4

Extend the same tests first, then the change-review protocol. Check ownership,
shared impact, outstanding work, fallback, evidence retention and the final gate.

### P3 — Reports and records

Covers: REQ-004, REQ-005, NFR-002; Design: D3, D4

Add regression checks in tests/test_implementation_records.py and adjust
conflicting expectations. Update the producer, implement-tasks source and
templates/docs/{implementation,review-code}-template.md. Check standalone,
resumed and incomplete delivery cases. Inspect the entry points for conflicts.

### P4 — Distribution and behavioral acceptance

Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, NFR-001, NFR-002; Design: D1, D2, D3, D4

Regenerate complete commands with internal/command_template_fragments.py,
refresh installed copies via project init and verify distribution. Exercise the
newly installed commands with hidden variants and controls in two independent
examples, one local and one shared. Compare actual work against withheld
expectations, including the complete reviews. Check stand-alone readability of
the records and challenge both delivery failure modes. Record evidence and
limitations in implementation.md. Run lint, formatting checks and the full
local suite. Complete independent feature review through implement-tasks.

## Risks and verification

Generated copies can drift. Compare installed artifacts and preserve authored
records and configuration. A broad reread can hide behind an incremental label.
Compare actual inspected surfaces and evidence reuse. A successful model run
cannot guarantee recall on another project. Record misses, repair verified
problems and repeat affected checks. Keep raw results outside the project.

## Requirements coverage

| Requirement | Phase and design |
| --- | --- |
| REQ-001 | P1, P4 via D1, D4 |
| REQ-002 | P1, P4 via D1, D4 |
| REQ-003 | P2, P4 via D2, D4 |
| REQ-004 | P3, P4 via D3, D4 |
| REQ-005 | P3, P4 via D3, D4 |
| NFR-001 | P4 via D4 |
| NFR-002 | P1–P4 via D1–D4 |
