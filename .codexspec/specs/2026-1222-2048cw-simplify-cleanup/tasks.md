# Tasks for local cleanup

Use the [plan](plan.md), [design](design.md) and [acceptance scenarios](spec.md).
For behavior changes, prove the new expectations fail for the intended
reason first. Use private disposable Git and cache fixtures only.

## P1. Baseline

- [x] T01 Establish comparable timings and test ownership. No dependency.
  Covers: NFR-002. Plan: P1.
  Inspect assertions in `tests/test_cleanup_{git,runtime,workflow}.py`,
  `tests/test_feature_review_cache.py` and `tests/test_review_cache_merge_policy.py`.
  Record collection, outcomes, worker settings, elapsed and cumulative case
  time in the implementation evidence. Distinguish mixed behavior from
  exclusive coverage.

## P2. Local helper

- [x] T02 Establish delivery and request validation in
  `src/codexspec/cleanup_runtime.py` and the focused Git and cache suites.
  Depends on T01. Covers: REQ-001, REQ-002, REQ-006. Plan: P2a.
  Verify exact selection and evidence across both inventories.

  **Test Scenarios**
  - A1 (S2) Accept precise category and feature selections. Reject malformed
    selectors and unauthorized operations.
  - A2–A3 (S3) Original delivery checks. T13 supersedes the requirement
    to bind merge evidence to both current tips.

  - A4 (S4) Distinguish integrated records from disappearance alone.

- [x] T03 Reclaim a complete feature cache and keep review handoff independent.
  Depends on T02. Covers: REQ-002, REQ-003, REQ-006, NFR-002. Plan: P2b.
  Update `src/codexspec/cleanup_runtime.py`, `tests/test_cleanup_runtime.py`,
  `tests/test_feature_review_cache.py` and `tests/test_review_cache_merge_policy.py`.
  Compare snapshots before and after each fixture operation.

  **Test Scenarios**
  - B1 (S4, S5) Find and remove only the approved integrated directory with
    multiple rounds, unfinished work and changed historical device number.
  - B2 (S5) Reject redirected boundaries and changed approvals.
    Preserve siblings and formal records.
  - B3 (S6) Preserve distinct publications, tokens and handoff. Release only
    finished work. Retain incomplete handoff evidence.
  - B4 (S6) Offer completed idle standalone reviews only when unfiltered by
    feature. Protect active, held and uncertain data.
  - B5 (S11) Simulate partial removal and verify reinspection and retry.

- [x] T04 Restrict Git cleanup to approved local components and account for
  every worktree change in `src/codexspec/cleanup_runtime.py` and
  `tests/test_cleanup_git.py`. Depends on T02.
  Covers: REQ-001, REQ-002, REQ-004, REQ-006, NFR-002. Plan: P2c.
  Verify native effects including retained refs, registrations and files.

  **Test Scenarios**
  - C1 (S1, S10) Remove selected merged worktree, branch and record.
    Protect unselected, primary and fixed workspaces.
  - C2 (S7) Identify staged, unstaged, untracked and ignored files.
    Permit accounted reproducible output and block unaccounted changes.
  - C3 (S8) Retain the worktree on unresolved versions, unsafe identity or
    actual use. Protect an invoking checkout.
  - C4 (S10, S11) Reclaim verified remnants and reject stale approvals.
    A fresh inspection after completion has no action.
  - C5 (S3, S10) Reject remote operations and unmerged discard.

## P3. Assistant and distribution

- [x] T05 Align the assistant procedure and verify an end-to-end decision.
  Depends on T03 and T04. Covers: REQ-001, REQ-002, REQ-003, REQ-004,
  REQ-005, REQ-006, NFR-001. Plan: P3.
  Edit `internal/command_templates/sources/`, the shared
  `internal/command_templates/fragments/review-lifetime.md` and
  `templates/review-code/change-review.md` as needed. Verify in
  `tests/test_cleanup_workflow.py` with real local effects and instruction
  checks. Preserve installation and upgrade checks.

  **Test Scenarios**
  - D1 (S1–S6) Verify both hosts instruct read-only grouping, precise
    selections, actual delivery, whole-directory approval and separate
    review handoff.
  - D2 (S7, S8) Preserve ignored and uncertain material, verify duplicates
    and show conflicts before allowing removal.
  - D3 (S9) Respect the decision to leave material pending. Exercise a
    requested separate branch, selected commit and verified merge without
    unrelated staging. Keep work on failure.
  - D4 (S10, S11) Check independent session, reinspection, partial reporting
    and verified completion.

- [x] T06 Synchronize help, command distribution and documentation.
  Depends on T05. Covers: NFR-001, REQ-003, REQ-005, REQ-006. Plan: P3.
  Check `README*.md`, localized guides in `docs/`, `CLAUDE.md` and
  `docs/internal/repository-layout.md`. Run the command fragment renderer,
  synchronize installations through the installer and verify helper parity,
  manifest accuracy, installation and published menu separation.

## P4. Verification

- [x] T07 Demonstrate speedup and verify the integrated change.
  Depends on T06. Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005,
  REQ-006, NFR-001, NFR-002. Plan: P4.
  Repeat the T01 measurements. Explain coverage and each delivery path.
  Run full applicable tests, lint, documentation and distribution checks,
  check repository hygiene and complete independent code review. Record
  evidence and remaining platform limits.

## P2d–P4. Revision after the fourth review

T01–T07 record the first implementation and its verification attempts.
Delivery remains open. Use the [confirmed revision](requirements.md) to
reassess findings without replacing earlier review records. Coordinate
the separate helper sections before the shared verification step.

- [x] T08 Select the exact delivered cache directory for manual removal.
  Depends on T03. Covers: REQ-002, REQ-003, REQ-006, NFR-002. Plan: P2d.
  Update the cache path in `src/codexspec/cleanup_runtime.py` and T03's
  tests. Check the approved tree under lock and keep handoff separate.

  **Test Scenarios**
  - E1 (S5) A fresh inspection includes same-path prior clones, renamed
    cached rounds, linked evidence and inconsistent or incomplete claims.
  - E2 (S5, S11) Reinspect and retry after a busy ledger outlasts the
    rounds. Protect redirected boundaries, siblings and stale selections,
    including a replacement published during the final file read.
  - E3 (S6) Verify independent reuse, handoff and standalone decisions.

- [x] T09 Enforce local storage and discovery boundaries in
  `src/codexspec/cleanup_runtime.py`, `tests/test_cleanup_delivery.py` and
  `tests/test_cleanup_git.py`. Depends on T04.
  Covers: REQ-002, REQ-004, REQ-006. Plan: P2d.

  **Test Scenarios**
  - F1 (S4, S10) A moved, renamed checkout with a Git-suffixed registration
    and new work protects both its cache and record. Distinguish retirement
    from recreation of the former branch at the delivered tip.
  - F2 (S7, S8) Expose readable files during a pending merge without
    authorizing removal. Cover submodules, detached operations and safe file
    names after classification fails. Include every independent repository
    root on normal, locked and busy checkouts. Preserve unsafe index protection.
  - F3 (S7) Reject disposal of an ignored independent bare repository.
    Retain ordinary approved output removal.

- [x] T10 Simplify Git reader discovery and approval in
  `src/codexspec/cleanup_runtime.py` and `tests/test_cleanup_git.py`.
  Depends on T04. Covers: REQ-001, REQ-004, REQ-006, NFR-001, NFR-002.
  Plan: P2d. Separate direct checks from complex configuration. Reconcile
  tests by actual protection and keep real Git outcome checks.

  **Test Scenarios**
  - G1 (S13) Protect direct readers. An unrelated ordinary remote allows
    normal local cleanup.
  - G2 (S13) Identify affected checkouts and complex expressions,
    file-based definitions and address mappings for offline verification.
    Preserve targets on unavailable evidence or uncertainty. Check anonymous
    addresses rewritten away from the target.
  - G3 (S10, S11, S13) Require a current, complete assessment for complex
    cases. Accept verified independence and reject changed inputs.

- [x] T11 Align the command, help, guides and both installations.
  Depends on T08–T10. Covers: REQ-001, REQ-003, REQ-004, REQ-006, NFR-001.
  Plan: P3. Update T05–T06 sources, regenerate and verify installed copies.

  **Test Scenarios**
  - H1 (S5, S6) Check both entry points for whole-directory authority and
    separate handoff, including evidence loss and recovery.
  - H2 (S13) Check offline agent verification, direct refusals, unresolved
    work and verified unrelated inputs in the assistant workflow.

- [x] T12 Reconcile all scenarios, compare matched timings and run P4 for
  the revised build. Depends on T11. Covers: REQ-001, REQ-002, REQ-003,
  REQ-004, REQ-005, REQ-006, NFR-001, NFR-002. Plan: P4.
  Verify unchanged platform and installation protections, run full quality
  checks and obtain independent review. Preserve all outstanding obligations.

## Revision for the current feature version

- [x] T13 Implement the revised S3 in the shared helper, cleanup command,
  installed copies and delivery tests. Depends on T12. Covers REQ-002,
  REQ-003 and REQ-006. Plan P2a, P3 and P4. Verify both inventories and
  approvals, regenerate both hosts and repeat independent verification.

  **Test Scenarios**
  - I1 (S3) Merged A stays eligible after default advance, rewind or revert,
    including after inspection. Test ordinary, squash and rebase merges.
  - I2 (S3, S11) Unmerged B invalidates evidence and approval for A.
    Keep B until merged. Reject a changed feature tip during removal.
  - I3 (S3, S7, S8) When records are insufficient, distinguish explicit
    confirmation of the exact version from ordinary removal approval.
    Preserve local files and verify no merge ledger is created.

## Coverage

| Plan | Requirements | Task | Scenarios |
| --- | --- | --- | --- |
| P1 | NFR-002 | T01 | S12 baseline |
| P2a | REQ-001, REQ-002, REQ-006 | T02 | A1–A4 |
| P2b | REQ-002, REQ-003, REQ-006, NFR-002 | T03 | B1–B5 |
| P2c | REQ-001, REQ-002, REQ-004, REQ-006, NFR-002 | T04 | C1–C5 |
| P3 | REQ-001 through REQ-006, NFR-001 | T05, T06 | D1–D4 and distribution checks |
| P2d | REQ-001 to REQ-004, REQ-006, NFR-001, NFR-002 | T08–T10 | E1–G3 |
| P3 | REQ-001, REQ-003, REQ-004, REQ-006, NFR-001 | T11 | H1–H2 |
| P4 | All | T07, T12 | S1–S13 verification |
| P2a, P3, P4 | REQ-002, REQ-003, REQ-006 | T13 | I1–I3 |

No unmapped tasks or unresolved dependencies.
