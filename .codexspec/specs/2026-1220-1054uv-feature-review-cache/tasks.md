# Tasks — Review caches by feature

These tasks apply the [plan](plan.md) to the [revised requirements](requirements.md).
Keep T01–T10 in the [implementation history](implementation.md). Use
isolated Git fixtures and establish failing cases before behavior changes.
Existing verified behavior needs regression confirmation only.

## P1 — Round handoff

- [x] T11 Distinguish published evidence, work-only reservations and whole-round grants through handoff and retry in `src/codexspec/cleanup_runtime.py`. Verify with `tests/test_feature_review_cache.py`. Covers: REQ-001, REQ-004, NFR-001; Plan: P1.

**Test Scenarios**

- A1 (S1) Verify independent rounds for unchanged code, correct feature placement and separate standalone storage.
- A2 (S4) Identify published results during active work, explicit holds and failed releases. Work-only actions leave reports intact.
- A3 (S7) Reject a redirected scope or replaced owner and preserve added files after publication.

## P2 — Attribution and integration

- [x] T12 Resolve feature ownership and merge state in `src/codexspec/cleanup_runtime.py` independently of differences between reports. Update isolated examples in `tests/test_feature_review_cache.py`, `tests/test_review_cache_merge_policy.py` and `tests/test_cleanup_runtime.py`. Depends on T11. Covers: REQ-002, REQ-003, NFR-001; Plan: P2.

**Test Scenarios**

- B1 (S2) Query a merged feature before and after checkout and branch deletion. List unknown or foreign data outside the exact filter.
- B2 (S2) Retain a branch at its starting revision, an unmerged tip and a retired branch lacking integration evidence. Verify a merged direct review needs no workflow records.
- B3 (S2) Reject inconsistent parent claims before and after loss of reachable history.
- B4 (S3) Show distinct locations independently when report contents, reviewed versions or fingerprints differ. Preserve unsafe individual locations.
- B5 (S8) Locate two older reports and a timestamp-only ledger after real commit, merge and removal. Reject ambiguous ownership.

## P3 — Selection and execution

- [x] T13 Apply authorized removal after a verified feature merge and preserve standalone use checks in `src/codexspec/cleanup_runtime.py`, tested in `tests/test_feature_review_cache.py` and `tests/test_cleanup_runtime.py`. Depends on T11 and T12. Covers: REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, NFR-001; Plan: P3.

**Test Scenarios**

- C1 (S4) A different active feature can review identical content without retaining unrelated items. After merge offer even active or held feature rounds, including work. Preserve running and held standalone rounds.
- C2 (S5) Vary old and new ledger status, pending work and missing closure. Only integration and ownership determine feature eligibility.
- C3 (S6) Apply partial selections, verify measured outcomes and preserve unselected entries and unknown neighbors. Only remove empty directories.
- C4 (S7) Invalidate stale approval on changed contents, changed standalone use, a changed branch or a replaced path.
- C5 (S8) Use the first proposal for both releases of historical results and the final legacy ledger. Retain ambiguous ownership. Check independent direct results alongside workflows.

## P4 — Command contract

- [x] T14 Align the cache instructions in `internal/command_templates/fragments/review-lifetime.md`, `internal/command_templates/sources/cleanup.md`, `internal/command_templates/sources/implement-tasks.md` and `templates/review-code/change-review.md`. Update `CLAUDE.md`, `docs/internal/repository-layout.md` and the test contracts in `tests/test_cleanup_workflow.py`, `tests/test_sdd_workflow_templates.py` and `tests/test_review_code_templates.py` where affected. Render and synchronize both integrations after T11–T13. Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, NFR-002; Plan: P4.

**Test Scenarios**

- D1 (S1) Both producers use feature and round IDs, private work release and independent formal records.
- D2 (S5) Same-feature compatible recovery selects the exact round. An unknown or changed producer version, incompatible round or ambiguity forces fresh complete review and rechecks unresolved work.
- D3 (S6) The rendered cleanup command identifies the branch and merge status, offers one explicit selection, warns about evidence loss and reports outcomes. No report comparison, occupancy check for features or prior cleanup upgrade is required.

## P5 — Verification

- [x] T15 Verify the revised merge and standalone policies after T11–T14. Run the [plan’s acceptance checks](plan.md#p5--acceptance), record scenario evidence in `implementation.md` and continue independent review in `review-code.md`. Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, NFR-003; Plan: P5.

**Test Scenarios**

- E1 (S8) Validate the end-to-end historical cleanup fixture and distributed helper parity. Check the preceding scenarios against the integrated tree before review.

## Coverage

| Plan and component | Task | Requirements | Scenarios |
| --- | --- | --- | --- |
| P1 (A) | T11 | REQ-001, REQ-004, NFR-001 | A1–A3 |
| P2 (B) | T12 | REQ-002, REQ-003, NFR-001 | B1–B5 |
| P3 (C) | T13 | REQ-002–006, NFR-001 | C1–C5 |
| P4 (D) | T14 | REQ-001–006, NFR-002 | D1–D3 |
| P5 (E) | T15 | REQ-001–006, NFR-003 | E1 |

No unmapped tasks. T14 source and test preparation can proceed alongside
runtime work. Its distribution check depends on the completed runtime.
