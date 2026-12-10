# Implementation Plan: CI/CD Efficiency

## Context and Goals

Implement design.md C1–C5 without reducing any current verification obligation.
The retained evidence establishes scope and timing; implementation must add
repeatable measurements and correctness controls before accepting improvements.
No new public command, release, automatic merge or paid service is part of this
plan. Existing native hooks, source/index safety and publication order remain.

## Plan-Level Decisions

### P-D1 — Verify the selectors before changing workflow conditions

Implement and exercise the local Git/JSON/proof boundaries before wiring job
selection. Use real temporary Git repositories and injected API responses;
network fixtures do not replace native Git/Windows behavior. Keep the complete
profile as the conservative default.

- **Covers**: REQ-002, REQ-004, REQ-005; **Design**: C2, C3, D1.

### P-D2 — Establish serial/parallel evidence without a reusable local bypass

Keep the local native hook serial and add lightweight JUnit/duration reporting
through its ordinary pytest CLI arguments. The complete parallel local run and
native serial hook provide actual current-tree case/outcome comparison. Compare
product coverage with the unchanged-source serial CI baseline and new parallel
CI; investigate differences rather than relying on percentages alone. Preserve
original case identities, count new cases separately and retain native controls.
Profiling experiments are distinct measurements, not a second release gate.

- **Covers**: REQ-003, REQ-006, REQ-009; **Design**: C1, C4, C5, D3, D4.

### P-D3 — Use feature-branch CI for native verification

After applicable local checks pass, use an authorized guarded feature commit and
feature-branch push/draft PR to exercise the actual six-job Actions matrix. Retain
exact head and tested checkout identities. Observe every applicable check and
continue recovery from proven external faults. Do not merge or publish a new
version. Final acceptance still requires independent code review and complete
implementation/review records.

- **Covers**: REQ-008, REQ-009, REQ-010; **Design**: C1, C3, C5.

## Ordered Implementation Phases

### P1 — Freeze baseline and coverage obligations

- Retain the six-run API baseline, PR tree proof and raw ignored evidence.
- Save current full collection identities and existing case source identity.
- Summarize every retained check/environment, including the locked launcher lane,
  floated matrix dependencies, native Windows and opt-in archive checks.
- Retain the 14-case cProfile result and its actual case/fixture timings.
- **Covers**: REQ-001, REQ-002, REQ-006, REQ-009; **Design**: C1, C4.

### P2 — Build conservative CI assessment and reference validation

- Add tests/test_ci_policy.py with real Git fixtures and API-boundary controls.
- Implement internal/ci_policy.py's assessment, strict marketplace comparison,
  inventory/source identity and trusted full-verification lookup.
- Cover full fallback, malformed data, changed inputs, non-passes and reference
  contract errors before connecting a narrower workflow branch.
- **Covers**: REQ-002, REQ-004, REQ-005, REQ-007, REQ-010; **Design**: C2.

### P3 — Optimize measured Git fixture discovery safely

- Add tests for fresh caller environment, hostile index/config variables,
  executable/PATH/selector changes, failed discovery and script-launcher fallback.
- Change tests/automation_test_support.py to cache only the stable native name
  catalogue with bounded invalidation; keep real Git, explicit fixture identity
  and fresh per-call environment construction.
- Repeat the same real 14-case profile and report discovery calls/time and outcomes.
- **Covers**: REQ-002, REQ-006, REQ-009; **Design**: C1, C4.

### P4 — Wire profiles, complete parallel matrix and reporting

- Add pytest-xdist only to development dependencies and synchronize uv.lock.
- Extend ci.yml with assessment, applicable reference verification and an explicit
  aggregate gate. Keep every full-mode platform/Python/native/package obligation.
- Use two workers for complete matrix tests with JUnit, durations and per-combination
  coverage/report artifacts. The locked launcher lint lane remains serial/full for
  broad changes; narrow mode selects the applicable metadata checks explicitly.
- Cancel obsolete runs only within the same PR, not main release commits.
- Add workflow contract/regression checks for both modes, unknown/failed selection,
  expected skips, required steps, changed policy and unchanged supported matrix.
- **Covers**: REQ-002..009, NFR-001, NFR-002; **Design**: C1, C2, C3, C4.

### P5 — Update maintainer sequencing and recovery instructions

- Update internal/references/release.md so static manual-stage preparation precedes
  the ordinary guarded native-hook verification, without another redundant full run.
- Add internal/references/ci.md and the relevant CLAUDE.md maintainer pointer.
- Document narrow-proof conditions/full fallback, retained unproved duplicates,
  artifact/source checks and continued automatic external recovery.
- Preserve user packaging boundaries, existing docs builds and publisher integrity.
- **Covers**: REQ-003, REQ-005, REQ-007, REQ-008, REQ-010; **Design**: C5, D2, D4.

### P6 — Complete evidence, checks and independent review

- Run focused policy, fixture, environment and workflow controls, including negative
  cases that must block or choose full; verify the actual report/selection outcome.
- Run the complete parallel suite locally and the actual serial native hook; compare
  collection/execution identities, statuses and required non-skips.
- Pass applicable all-file static/hooks, strict docs, maintainer/distribution, build,
  archive-content and Twine gates. Retain source/environment/command identities.
- Run and observe native Actions validation on the exact feature target. Compare
  current parallel coverage and timings with matching serial evidence, identifying
  fixture/profile changes and external capacity separately.
- Exercise the narrow route with real-Git fixture replay and validated API contracts;
  a new live marketplace publication is outside this feature. Disclose that limit.
- Complete the independent review-code loop; repair verified issues and revalidate
  affected evidence. Reconcile implementation.md/review-code.md, stable links,
  actual reports and current delivery status separately from the code verdict.
- **Covers**: REQ-001..010, NFR-001, NFR-002; **Design**: C1..C5, Evidence Contracts.

## Verification Strategy

Every implementation task has explicit happy/boundary/failure scenarios in tasks.md.
Selection tests include nontrivial changed inputs and proof provenance, not only job
names. Workflow checks prove that unknown/failed assessment cannot become an empty
success. Matrix/native sentinel and opt-in package verification remain executed.
Fixture tests include actual caller-owned index/config safety and dynamic command
selection, plus count-based evidence of removed discovery subprocesses. Performance
reports distinguish real measurements from projected future workflow savings.

## Risks and Recovery

| Risk | Verification / recovery |
| --- | --- |
| Reuse accepts incomplete or wrong-source evidence | Wrong SHA/repo/event/workflow/jobs/steps and changed-input negative controls; full fallback/block |
| A faster test run omits cases or changes isolation | Current collection/JUnit sets, real Git/environment regressions, coverage and native matrix |
| Parallel resource contention exposes a failure | Investigate cause and preserve assertions/native semantics; do not auto-rerun a code defect to green |
| External runner/API outage | Preserve identity and successes; continue automatic recovery until required verification succeeds |
| Unproved PR/main or dependency-environment equivalence | Retain complete execution and record why it was not removed |

## Requirements Coverage

| Spec requirement | Design | Plan |
| --- | --- | --- |
| REQ-001 | C1 | P1, P6 |
| REQ-002 | C1..C4 | P1..P4, P6 |
| REQ-003 | C2, C3, C5 | P4..P6 |
| REQ-004 | C2, C3 | P2, P4, P6 |
| REQ-005 | C2, C3, C5 | P2, P4..P6 |
| REQ-006 | C1, C4 | P1, P3, P4, P6 |
| REQ-007 | C2, C3, C5 | P2, P4..P6 |
| REQ-008 | C3, C5 | P4..P6 |
| REQ-009 | C1, C3, C4, C5 | P1, P3, P4, P6 |
| REQ-010 | C2, C5 | P2, P5, P6 |
| NFR-001 | C1..C4 | P1..P4, P6 |
| NFR-002 | C1..C5 | P1..P6 |
