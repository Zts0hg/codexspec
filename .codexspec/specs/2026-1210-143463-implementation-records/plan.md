# Implementation Plan: Implementation Records

## Context and Goals

Implement the approved [design](design.md) and [specification](spec.md) in the
existing instruction-driven workflow. Deliver two persistent records with
continuous history, isolated code review and separately validated record delivery.
No new public command, configuration switch, dependency or resolver/envelope
schema is introduced. No bulk historical backfill or unrelated cleanup is planned.

## Plan-Level Decisions

1. Implement contracts and record templates together before regenerating installed
   forms, so existing distribution checks see one coherent change.
2. Use targeted template/installation contracts plus scenario walkthroughs for
   agent behavior. Tests assert installed behavior contracts and real template
   delivery; do not claim they measure live-agent obedience.
3. Prepare a worktree-local Python 3.11+ environment with the dev extra. Use normal
   rendering/init for derived files; never manually edit generated command copies.
   Run tests outside Git fixture roots, retaining logs outside the reviewed files.

## P1. Record workflow and evidence boundary

**Covers: REQ-001 through REQ-014, NFR-001, NFR-002; Design: C1, C2, C3, D1 through D4**

- Add templates/docs/implementation-template.md and review-code-template.md with
  current summaries, stable links, chronological sections, actual evidence and
  explicitly not-performed initial states.
- Extend internal/command_templates/sources/implement-tasks.md with initialization,
  continuation, per-event recording, faithful round archiving, separate completeness
  checks, publication identity verification and distinct delivery outcome.
- Update templates/review-code/change-review.md and the review-code coordinator
  source where needed for the narrow current-feature record boundary, sanitized
  fresh-review input and domain-separated projected identity. Keep full inventory
  accounting, existing schemas and every other selected artifact in scope.
- Update auto-dev's implementation handoff and completion wording so code PASS
  without complete record delivery does not mark a blueprint feature complete.
- Add focused contract and actual installation tests in
  tests/test_implementation_records.py. Keep existing review/SDD contracts aligned
  only where a previously binding rule is expressly refined by DEC-007.

## P2. Distribution and user documentation

**Covers: REQ-001, REQ-003, REQ-008, REQ-010 through REQ-014, NFR-001, NFR-002; Design: C2, C4, D1, D3, D4**

- Render opted-in command outputs with internal/command_template_fragments.py.
- Run normal init against this selected worktree for Claude and Codex, preserving
  project-authored context and configuration, then check distribution consistency.
- Explain the two files, continuous task resumption, round links and distinct
  delivery/code verdict in README.md, docs/en/user-guide/commands.md and
  docs/en/user-guide/workflow.md. Amend CLAUDE.md's maintainer behavior notes.
- Keep review-only runtime caches documented separately from human feature records.

## P3. Verification and independent acceptance

**Covers: REQ-001 through REQ-014, NFR-001, NFR-002; Design: C1 through C4**

- Run focused record tests and affected review/SDD, host integration and installer
  tests; fix regressions from the changed contract.
- Run full repository tests, applicable lint/Markdown checks, renderer distribution
  checks, maintainer entry checks and package archive inspection.
- Walk through initial use, interrupted repair, repeated finding IDs, false
  positives, unavailable review, empty/old record adoption, archive-only
  publication, other-file edits and attempted input leakage.
- Freeze the implementation evidence, invoke the selected feature's independent
  review gate, verify and repair supported findings, and repeat under the existing
  complete/incremental policy.
- Maintain implementation.md and review-code.md for this feature using the new
  policy. Require code review and separately verified complete records before
  reporting delivery complete.

## Dependency Order

P1 precedes P2; P1 and P2 precede final P3 acceptance. Focused checks run during P1
and P2. Final review begins only after derived files and mandatory checks are stable.
No commit, push, merge or release is added by this plan.

## Risks and Verification Limits

- Broad diffs/searches may accidentally reveal the excluded reports: contracts must
  cover primary, specialist, mirror and search inputs, not only prompt text.
- Record publication can invalidate review identity: compare non-record evidence
  before and after; never use a name-only exclusion for unrelated files.
- Artifact declarations are agent instructions: automated contracts and installation
  tests support them, but no live-model compliance rate is claimed.
- Old review caches are runtime state, not the authority for feature history;
  unavailable cache must not erase records or authorize invented conclusions.

## Requirements Coverage

| Requirement | Plan | Design |
|---|---|---|
| REQ-001 | P1, P2, P3 | C1, C2, D1 |
| REQ-002 | P1, P3 | C1, D2 |
| REQ-003 | P1, P2, P3 | C2, D4 |
| REQ-004 | P1, P3 | C1, D2 |
| REQ-005 | P1, P3 | C1, C3, D3 |
| REQ-006 | P1, P3 | C1, C2 |
| REQ-007 | P1, P3 | D2 |
| REQ-008 | P1, P2, P3 | C2, C4, D2 |
| REQ-009 | P1, P3 | C1, C2, D4 |
| REQ-010 | P1, P2, P3 | C1, D1, D2 |
| REQ-011 | P1, P2, P3 | C1, C3, D3, D4 |
| REQ-012 | P1, P2, P3 | C3, D3 |
| REQ-013 | P1, P2, P3 | C1, C3, D3, D4 |
| REQ-014 | P1, P2, P3 | C1, C2, D2 |
| NFR-001 | P1, P2, P3 | C1, C2, C4 |
| NFR-002 | P1, P2, P3 | C3, C4, D3 |

## Open Items

None.
