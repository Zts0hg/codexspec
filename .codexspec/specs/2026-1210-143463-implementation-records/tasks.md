# Tasks: Implementation Records

## P1 — Record workflow and evidence boundary

- [x] T001 Implement continuous human records and delivery checks.
  **Covers: REQ-001 through REQ-011, REQ-013, REQ-014, NFR-001; Plan: P1.**
  Update internal/command_templates/sources/implement-tasks.md and add
  templates/docs/implementation-template.md and review-code-template.md.
  Add tests/test_implementation_records.py contracts before the corresponding
  instruction changes, observe their expected failures, and verify afterward.
  Existing tasks and issues remain authoritative for their own responsibilities.
  Dependencies: none.
  **Test Scenarios**:
  - S01: Both templates install for Claude, Codex and both hosts, with unknown/not-performed initial status.
  - S02: Re-entry preserves history, continues identifiers and unfinished work, without invocation grouping or replaying completed tasks.
  - S03: A repair links its originating round/finding and later review; repeated local IDs and several batches per round remain unambiguous.
  - S04: Refutations, unsuccessful repairs, maintenance dispositions and unavailable verification remain visible; actual evidence is not invented.
  - S05: Complete code PASS plus missing or inconsistent record evidence remains incomplete delivery.

- [x] T002 Enforce the narrow archival boundary for independent review.
  **Covers: REQ-005, REQ-008, REQ-009, REQ-011, REQ-012, REQ-013, NFR-002; Plan: P1.**
  Update templates/review-code/change-review.md and
  internal/command_templates/sources/review-code.md where coordinator rules need
  alignment, plus the caller's exact-target validation in implement-tasks.md.
  Add focused contracts before changes and retain existing schema/resolver tests.
  Dependencies: T001.
  **Test Scenarios**:
  - S06: Only the selected feature's validated process records are withheld; other paths, templates, authoritative artifacts and renamed code stay in scope.
  - S07: Primary/specialist, broad search/diff and mirror inputs do not expose archive contents; inability to isolate is INCONCLUSIVE.
  - S08: Record-only publication preserves non-record review identity; other changed evidence requires verification/re-review, and old incompatible caches are not reused.
  - S09: Unreadable/redirected records and incomplete or mismatched archival evidence cannot produce successful delivery.

## P2 — Distribution and user documentation

- [x] T003 Integrate delivery semantics with auto-dev, supported hosts and documentation.
  **Covers: REQ-001, REQ-003, REQ-008, REQ-010 through REQ-014, NFR-001, NFR-002; Plan: P2.**
  Update internal/command_templates/sources/auto-dev.md so code PASS alone cannot
  complete a feature with incomplete records. Render command sources and run normal
  worktree-local init for both hosts, checking distributed and installed forms.
  Explain records in README.md, docs/en/user-guide/commands.md,
  docs/en/user-guide/workflow.md and CLAUDE.md.
  Dependencies: T001, T002.
  **Test Scenarios**:
  - S10: Auto-dev requires complete delivery as well as code PASS; invocation inherits configuration and the same recording rules.
  - S11: Installed Claude/Codex forms retain equivalent recording and isolation contracts; source/output distribution checks pass.
  Deterministic documentation verification: references, terminology and cache/archive distinction.

## P3 — Verification and review readiness

- [x] T004 Complete deterministic checks, scenario mapping and frozen review handoff.
  **Covers: REQ-001 through REQ-014, NFR-001, NFR-002; Plan: P3.**
  Run focused and affected tests, complete repository tests, applicable lint/Markdown
  checks, distribution and maintainer checks, and inspect built package inclusion.
  Record actual results and scenario evidence in implementation.md; create
  review-code.md in the not-yet-reviewed state. Check working-tree paths and freeze
  all non-record changes before independent final review.
  Dependencies: T003.
  Verification: enumerate S01 through S11 against actual assertions; perform the
  specified resumption/identity/publication walkthroughs and disclose no live-model
  reliability measurement. The command's mandatory final review and repair loop
  follows task completion; archive each actual result and require separate record
  completeness before reporting delivery.

## Dependencies

T001 → T002 → T003 → T004 → mandatory implement-tasks final review and delivery gate.

## Coverage

| Plan / Requirements | Task | Verification |
|---|---|---|
| P1; REQ-001 through REQ-011, REQ-013, REQ-014, NFR-001 | T001 | S01 through S05 |
| P1; REQ-005, REQ-008, REQ-009, REQ-011 through REQ-013, NFR-002 | T002 | S06 through S09 |
| P2; distribution, continuity, status and isolation | T003 | S10, S11, docs checks |
| P3; every REQ/NFR and final scenario self-check | T004 | Focused/full checks, packaging, scenario mapping, independent gate |

No unmapped tasks. No added commit, push, merge or release task.
