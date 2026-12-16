# Tasks for feature cleanup

Follow the [plan](plan.md). Start each testable task with failing regression
cases, then implement and run the cases. Use isolated disposable fixtures
for changes to Git, service examples and cache removal. Never target user data.

## P1. Runtime and ownership

- [x] T01. Establish the private protocol, scope checks and review lifetime in `src/codexspec/cleanup_runtime.py`. Exercise the standalone file in `tests/test_cleanup_runtime.py`.
  Dependencies: none.
  Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-009, NFR-001, NFR-002; Plan: P1.

  **Test Scenarios**

  - S1. Concurrent rounds have distinct work areas in one repository store, including across linked checkouts.
  - S2. Verified caller and standalone handoffs remove only the owner's disposable data and report measured usage.
  - S3. Missing confirmations, invalid proof, a hold, an interrupted release or replay cannot remove active or retained data.
  - S14a. A redirected or in-repository cache, a foreign Git environment or unsafe control file cannot divert cleanup.

## P2. Manual inspection and local cleanup

- [x] T02. Implement scoped historical inspection and revalidated cache removal in the same runtime. Extend `tests/test_cleanup_runtime.py`.
  Dependencies: T01.
  Covers: REQ-003, REQ-004, REQ-006, REQ-009, NFR-001; Plan: P2.

  **Test Scenarios**

  - S4a. Observe an empty or populated store without mutation. Scope by kind and feature and reject malformed requests.
  - S5a. Recognize attributable old copies, keep unknown entries and protect evidence while in use.
  - S5b. A completed external result needs separate approval and independent inactivity checks.
  - S13a. Detect changed observations, report partial failure, re-inspect and retry without clearing siblings.

- [x] T03. Reconcile ordinary features and independently removable components in the runtime. Use disposable real Git cases in `tests/test_cleanup_git.py`.
  Dependencies: T01.
  Covers: REQ-003, REQ-005, REQ-006, REQ-007, REQ-009, NFR-001; Plan: P2.

  **Test Scenarios**

  - S4b. Inventory only the selected feature and leave source checkout, index and refs untouched.
  - S6. Detect staged, unstaged, hidden, ignored and untracked files and disclose unique commits.
  - S7. Classify verified remnants while protecting fixed, ambiguous, locked and unfinished worktrees.
  - S8. Reject changed state and authorization for a different object or operation.
  - S10. Remove an idle merged worktree independently, preserve the branch when selected, then clean approved remaining components.
  - S11. Require specific informed discard for a tip missing from local default history.
  - S14b. Reject unsafe registrations, path redirection, an occupied or invoking worktree and unresolved dependencies.

## P3. Remote operation

- [x] T04. Implement named remote observation and guarded deletion. Exercise only disposable local bare remotes in `tests/test_cleanup_git.py`.
  Dependencies: T03.
  Covers: REQ-006, REQ-008, REQ-009, NFR-001; Plan: P3.

  **Test Scenarios**

  - S12a. Delete only a requested, separately approved, freshly verified merged remote branch.
  - S12b. Refuse changed endpoints or tips, missing proof, non-merged history and absent authorization.

## P4. Host integration

- [x] T05. Connect review and cleanup instructions in `internal/command_templates/sources/` and `templates/review-code/`. Check both callers and scoped authorization with `tests/test_cleanup_workflow.py`.
  Dependencies: T02, T03, T04.
  Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, REQ-007, REQ-008, REQ-009, NFR-001, NFR-002; Plan: P4.

  **Test Scenarios**

  - S2a. Both review modes and the implementation caller respect verified handoff, retention, isolation and fallback.
  - S9. Follow a mixed asset, selected commit, integration and local service example. Preserve unrelated staging. Stop on conflict or missing consent.
  - S13b. A partial approval or failed step leaves a truthful report, dependent work paused and an explicit retry path.

- [x] T06. Register the command, translate catalogs and install the bundled tool in `src/codexspec/`, `templates/translations/` and the installation renderer. Cover both hosts and single-host installs in `tests/test_cleanup_workflow.py` and existing installer suites.
  Dependencies: T05.
  Covers: REQ-003, REQ-009, NFR-001, NFR-002; Plan: P4.

  **Test Scenarios**

  - S15a. Fresh initialized projects and the plugin run the helper with Python and Git alone. Counts, command rendering and installed bytes agree.
  - S15b. Missing and unsafe helper destinations cannot cause fallback, silent partial installation or damage to unrelated data. Verify migration, non-forced refresh and language updates. Exercise the previous caller's one-step upgrade, the precise committed-file exception in DEC-003, dirty-file refusal and the current planner's ownership check.

## P5. Distribution

- [x] T07. Validate published and prospective distributions separately in `internal/release.py`, `internal/command_template_fragments.py` and the tag checks in `internal/ci_policy.py`. Add release, CI and archive regressions.
  Dependencies: T06.
  Covers: REQ-003, NFR-002, NFR-003; Plan: P5.

  **Test Scenarios**

  - S16a. A valid preceding tag remains selectable while the new complete bundle is checked independently.
  - S16b. Reject an incorrect published menu, internal exposure, missing or stale helper and malformed new release bundle.

- [x] T08. Align `README*.md`, affected site guidance, `CLAUDE.md`, `docs/internal/repository-layout.md` and `internal/references/release.md`. Render commands and run both-host initialization in this checkout. Check installation metadata, translation completeness, published menu preservation, package contents and strict docs builds.
  Dependencies: T07.
  Covers: REQ-003, NFR-002, NFR-003; Plan: P5.

## P6. Verification

- [x] T09. Verify all scenarios, lint, static distribution checks and the full project suite. Record actual results in `implementation.md`. After this checkpoint run independent review on stable evidence, preserve formal reports and check both records.
  Dependencies: T08.
  Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, REQ-007, REQ-008, REQ-009, NFR-001, NFR-002, NFR-003; Plan: P6.

## Coverage

| Plan | Task | Specification | Scenarios |
| --- | --- | --- | --- |
| P1 | T01 | REQ-001, REQ-002, REQ-003, REQ-004, REQ-009, NFR-001, NFR-002 | S1, S2, S3, S14a |
| P2 | T02 | REQ-003, REQ-004, REQ-006, REQ-009, NFR-001 | S4a, S5a, S5b, S13a |
| P2 | T03 | REQ-003, REQ-005, REQ-006, REQ-007, REQ-009, NFR-001 | S4b, S6, S7, S8, S10, S11, S14b |
| P3 | T04 | REQ-006, REQ-008, REQ-009, NFR-001 | S12a, S12b |
| P4 | T05 | REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, REQ-007, REQ-008, REQ-009, NFR-001, NFR-002 | S2a, S9, S13b |
| P4 | T06 | REQ-003, REQ-009, NFR-001, NFR-002 | S15a, S15b |
| P5 | T07 | REQ-003, NFR-002, NFR-003 | S16a, S16b |
| P5 | T08 | REQ-003, NFR-002, NFR-003 | Deterministic checks |
| P6 | T09 | REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, REQ-007, REQ-008, REQ-009, NFR-001, NFR-002, NFR-003 | Deterministic checks |

All tasks are mapped. T08 and T09 verify delivery and do not introduce new behavior.
