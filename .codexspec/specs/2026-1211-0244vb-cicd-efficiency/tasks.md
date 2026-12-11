# Tasks: CI/CD Efficiency

The confirmed requirements, spec, design and plan govern these tasks. Dependencies
are task IDs below. All paths are relative to the selected feature workspace.
No task authorizes merging or publishing a release.

## P1 — Baseline

- [x] **T01 — Preserve obligations and comparable baseline.**
  Outcome: retain source-bound baseline, collection identities and check/environment
  inventory in discovery-evidence.md and evidence/; raw profiles remain in ignored
  dist/cicd-efficiency-evidence/. Depends: none.
  Covers: REQ-001, REQ-002, REQ-006, REQ-009, NFR-001, NFR-002; Plan: P1.
  Verification: reconcile six run/job profiles, duplicate-record treatment,
  14-case cProfile and serial collection; identify native/opt-in checks separately.

## P2 — CI assessment and reference contract

- [x] **T02 — Specify conservative selection/proof controls in tests.**
  Outcome: failing tests/test_ci_policy.py cases exercise real Git objects and
  injected trusted/untrusted API data. Depends: T01.
  Covers: REQ-002, REQ-004, REQ-005, REQ-007, REQ-010, NFR-001, NFR-002; Plan: P2.
  Test Scenarios:
  - T02-S1: only canonical ref/version changes, equal inventory and full trusted
    tag-source evidence permit marketplace mode with provenance.
  - T02-S2: behavior/mixed/version/policy/dependency/mode changes choose full.
  - T02-S3: duplicate/nonfinite/precision-losing or malformed JSON, ambiguous entries, unsafe refs,
    noncanonical versions, moved/unmerged tags and changed exposed resources fail
    reference validation or choose full as appropriate.
  - T02-S4: wrong repository/SHA/event/workflow, incomplete/failed/cancelled jobs,
    skipped mandatory steps/native checks and narrow prior runs cannot certify reuse.
  - T02-S5: missing/inaccessible/malformed/paginated API evidence falls back to full;
    reference contract failure remains blocking independently of fallback.

- [x] **T03 — Implement assessment and independent reference validation.**
  Outcome: internal/ci_policy.py reads committed objects, emits fixed JSON/Actions
  outputs, proves only the closed pointer update and validates ref contracts.
  Depends: T02. Covers: REQ-002, REQ-004, REQ-005, REQ-007, REQ-010,
  NFR-001, NFR-002; Plan: P2.
  Verification: T02-S1..S5 pass; CLI JSON/output values contain no evaluated data.
  Test Scenarios: T03-S1 maps T02-S1; T03-S2 maps T02-S2; T03-S3 maps T02-S3;
  T03-S4 maps T02-S4; T03-S5 maps T02-S5.

## P3 — Git fixture discovery

- [x] **T04 — Establish fixture cache safety controls before optimization.**
  Outcome: test controls in tests/test_automation_test_support.py (new) establish
  fresh environment and cache invalidation. Depends: T01.
  Covers: REQ-002, REQ-006, REQ-009, NFR-001, NFR-002; Plan: P3.
  Test Scenarios:
  - T04-S1: repeated native Git discovery is cached while each environment is fresh.
  - T04-S2: hostile caller index/config variables never reach fixture Git and caller
    state survives actual repository operations.
  - T04-S3: PATH/executable/stat/execution selector changes invalidate discovery.
  - T04-S4: unknown/script launchers and failed discovery remain uncached with the
    conservative fallback removal intact.

- [x] **T05 — Cache only stable Git variable names and reprofile.**
  Outcome: tests/automation_test_support.py retains real Git and explicit identity
  while avoiding repeated native catalogue subprocesses. Depends: T04.
  Covers: REQ-002, REQ-006, REQ-009, NFR-001, NFR-002; Plan: P3.
  Verification: T04 controls and unchanged 14-case profile; retain counts/timings.
  Test Scenarios: T05-S1 maps T04-S1; T05-S2 maps T04-S2; T05-S3 maps T04-S3;
  T05-S4 maps T04-S4.

## P4 — Workflow execution

- [x] **T06 — Wire conservative workflow modes and complete parallel reporting.**
  Outcome: .github/workflows/ci.yml, pyproject.toml, uv.lock and
  .pre-commit-config.yaml retain obligations, add two-worker matrix/JUnit/coverage,
  serial hook reports, PR-only cancellation and an explicit aggregate gate.
  Depends: T03, T05. Covers: REQ-002..009, NFR-001, NFR-002; Plan: P4.
  Verification: workflow contract controls (tests/test_ci_policy.py), lock sync,
  full local execution and actual supported remote matrix in T08.
  Test Scenarios:
  - T06-S1: full mode retains locked lint suite, all six floated matrix suites,
    serial zero-skip native Windows cases and real archive/build/Twine checks.
  - T06-S2: proved marketplace mode runs applicable static/contract/ref checks and
    records the trusted full source result.
  - T06-S3: failed/unknown assessment or unexpected failed/cancelled/skipped expected
    jobs cannot become an aggregate success.
  - T06-S4: obsolete PR cancellation cannot cancel distinct main release commits;
    policy changes trigger their own verification.
  - T06-S5: every matrix run emits uniquely named case/timing/coverage artifacts;
    worker scheduling preserves collection, outcomes and isolation.

## P5 — Maintainer instructions

- [x] **T07 — Document single-owner local verification and recovery.**
  Outcome: internal/references/release.md and new internal/references/ci.md explain
  static preparation followed by native guarded hooks once, selection/proof scope,
  fallback, retained duplicates and continuous external recovery; CLAUDE.md links it.
  Depends: T06. Covers: REQ-003, REQ-005, REQ-007, REQ-008, REQ-010; Plan: P5.
  Verification: commands match hook stages and actual CLI; package/tag/marketplace
  ordering and publisher integrity remain unchanged; deterministic docs checks pass.

## P6 — Acceptance and delivery evidence

- [x] **T08 — Verify quality, performance and exact-target CI.**
  Outcome: evidence/ and discovery-evidence.md record before/after actual profiles,
  full serial/parallel cases/outcomes and coverage, applicable static/docs/package/
  install checks and actual exact-head six-combination CI. Depends: T06, T07.
  Covers: REQ-001..010, NFR-001, NFR-002; Plan: P6.
  Test Scenarios:
  - T08-S1: policy/fixture negative controls pass and invalid inputs visibly fall
    back or block rather than becoming false successes.
  - T08-S2: parallel/full native serial execution retains original case identities,
    outcomes, assertions and product coverage; new cases are counted separately.
  - T08-S3: native Windows cases execute three successes on each Windows version;
    archive opt-in checks and installed/distribution boundary checks pass.
  - T08-S4: representative behavior/docs/version/marketplace/PR-merge observations
    distinguish measured and replayed results, real execution and hosted waiting.
  - T08-S5: proven external failure preserves target/successes and recovers until
    pass; a real defect is diagnosed/repaired, never blindly retried as infrastructure.
  Verification: stage intended changes, invoke commit-staged for guarded commit,
  push only after applicable local gates, use draft PR to obtain exact-target CI;
  retain worktree and do not merge/publish.

- [x] **T09 — Complete independent review and reconcile process records.**
  Outcome: implementation.md and review-code.md preserve actual work, review
  attempts/findings/treatments/results and current delivery state. Depends: T08.
  Covers: REQ-001, REQ-002, REQ-009, REQ-010, NFR-001, NFR-002; Plan: P6.
  Verification: fresh complete feature review under review-code protocol; repair
  verified defects and revalidate affected gates; source-report fidelity, stable
  anchors/links and separate record-delivery checks pass. No guessed verdicts.
  Execution checkpoint: review/repair work and source-record reconciliation are
  complete through round 3. This checkbox records performed work, not final code
  acceptance. The mandatory new complete review remains pending under the
  implementation workflow; delivery stays incomplete until it passes.

## Coverage

| Plan/design | Requirements | Tasks / scenarios |
| --- | --- | --- |
| P1 / C1 | REQ-001,002,006,009; NFR-001,002 | T01 |
| P2 / C2 | REQ-002,004,005,007,010; NFR-001,002 | T02, T03; S1..S5 each |
| P3 / C4 | REQ-002,006,009; NFR-001,002 | T04, T05; S1..S4 each |
| P4 / C3,C4 | REQ-002..009; NFR-001,002 | T06; S1..S5 |
| P5 / C5 | REQ-003,005,007,008,010 | T07 |
| P6 / C1..C5 | REQ-001..010; NFR-001,002 | T08 S1..S5; T09 |

Dependencies form T01 → {T02→T03, T04→T05} → T06 → T07 → T08 → T09.
No unmapped tasks. Baseline/evidence, documentation and process-record tasks use
deterministic verification; behavior-changing tasks enumerate concrete controls.
