# Tasks: Internal Release Workflow

## P1: Release checks and publisher

- [x] **T1**: Implement and test read-only release checks in `internal/release.py`.
  **Covers:** REQ-003, REQ-004, REQ-006; **Plan:** P1; **Dependencies:** none.
  Test Scenarios:
  - S01: Preserve any current major/minor; explicit version wins; reject malformed versions.
  - S02: Four metadata versions match; missing/mismatched values fail.
  - S03: Clean merged-main production succeeds; tracked/untracked dirt, foreign Git override,
    non-main HEAD, failed remote lookup, local/remote existing tag fail without mutation.
  - S04: Exactly one correct wheel/sdist accepted; wrong version/name, missing/extra archives
    and leaked internal resources rejected.
  - S05: Online matching/missing files distinguished; mismatched/yanked/extra files,
    malformed metadata and non-404 network failures rejected.

- [x] **T2**: Refactor `publish.sh` and exercise it with fake tools.
  **Covers:** REQ-004, REQ-006; **Plan:** P1; **Dependencies:** T1.
  Test Scenarios:
  - S06: Checks/build/upload/hash verification precede production tag/push; no commit/staging.
  - S07: TestPyPI and skip-tag suppress tags; removed/unknown options fail before side effects.
  - S08: Preflight/distribution/build/archive/twine/upload/online-check failures prevent tags;
    pre-existing online files prevent reupload; failed upload preserves artifacts.

## P2: Maintainer entry and boundaries

- [x] **T3**: Add authored release entry and generated skill; register repository validation.
  **Covers:** REQ-001, NFR-001; **Plan:** P2; **Dependencies:** none.
  Paths: `.claude/commands/codexspec/release.md`,
  `.agents/skills/codexspec-release/SKILL.md`, `internal/maintainer_doc_skills.py`,
  `internal/command_template_fragments.py`, existing maintainer tests.
  Test Scenarios:
  - S09: Native entry derives from source; missing/stale entries fail checks; init/public
    metadata remain free of all internal entries.

- [x] **T4**: Enforce plugin/package isolation and update CI triggers.
  **Covers:** REQ-001, REQ-005, NFR-001; **Plan:** P2; **Dependencies:** T3.
  Paths: `.claude-plugin/marketplace.json`, `.github/workflows/ci.yml`,
  `tests/test_review_standards.py`, `tests/test_package_contents.py`.
  Test Scenarios:
  - S10: Plugin list includes exactly public and compatibility entries; missing public
    entries, directory-wide exposure and internal release entry rejected.
  - S11: Built wheel/sdist contain no release entry/helper/reference; existing commands and
    commit/review resources remain present.

## P3: Procedure and guidance

- [x] **T5**: Author `internal/references/release.md`; consolidate runbook and version
  convention; update AGENTS/CLAUDE/constitution/layout guide.
  **Covers:** REQ-002, REQ-003, REQ-005, REQ-006, NFR-001; **Plan:** P3;
  **Dependencies:** T1, T2, T3, T4.
  Verification: trace every procedure step to requirements; manually walk a fresh release,
  local-hook failure, CI failure, partial upload, completed upload with tag failure,
  existing GitHub Release and marketplace-only retry. Confirm existing skills own their
  operations, existing authorization is respected, no real release or auto-merge occurs.

## P4: Verification

- [x] **T6**: Run targeted/full tests, static checks, generation/distribution checks,
  package build/inspection and strict docs build; freeze evidence and complete isolated
  full-feature review.
  **Covers:** REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, NFR-001;
  **Plan:** P4; **Dependencies:** T1, T2, T3, T4, T5.
  Verification: record actual commands/results and S01-S11 mapping in verification.md.

## Coverage

| Plan | Requirements | Tasks / scenarios |
|---|---|---|
| P1 | REQ-003, REQ-004, REQ-006 | T1/S01-S05, T2/S06-S08 |
| P2 | REQ-001, REQ-005, NFR-001 | T3/S09, T4/S10-S11 |
| P3 | REQ-002, REQ-003, REQ-005, REQ-006, NFR-001 | T5 |
| P4 | All | T6 |

No unmapped tasks. No actual publication, push or merge is part of verification.
