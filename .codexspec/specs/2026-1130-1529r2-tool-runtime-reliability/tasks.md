# Tasks: Tool Runtime Reliability

**Authority**: [requirements.md](requirements.md), [spec.md](spec.md), [design.md](design.md), [plan.md](plan.md)
**Status**: Components implemented; native verification and final isolated gate pending
**Execution**: Document order; executable repairs use red → green verification.
All paths are relative to the selected feature worktree. Mark a task complete
only when its scenarios have implemented tests/assertions or its deterministic
document verification is complete. Record evidence in verification.md.

## P1: Creation and delivery

### T01 — Reject conflicting new-feature allocation

- [x] Repair Bash/PowerShell in-place feature creation without changing enabled routing/resume.
- **Paths**: scripts/bash/create-new-feature.sh; scripts/powershell/create-new-feature.ps1; tests/scripts/bash/test_create_new_feature.py; tests/scripts/powershell/test_create_new_feature.py; scoped new regression fixtures where useful.
- **Dependencies**: none
- **Covers**: REQ-001, NFR-002; **Plan**: P1
- **Test Scenarios**:
  - T01-S1: New identity succeeds, creates initial requirements and required branch.
  - T01-S2: Existing full directory (including empty) rejects without changing its contents.
  - T01-S3: Existing branch without directory rejects without adopting branch or writing docs.
  - T01-S4: Failed branch creation returns failure and never writes requirements or reports success.
  - T01-S5: Linked/redirected feature destination or storage parent rejects and preserves target.
  - T01-S6: Two same-identity allocations cannot both write; existing recovery/routing continues to use original identity under existing tests.
  - T01-S7: Same short name with a different generated ID remains valid.
- **Verification**: Real Git and deterministic identity/failed-checkout fixtures; corresponding platform scripts and existing worktree tests.

### T02 — Deliver executable installed entry points

- [x] Correct tracked direct-entry modes and init permission handling.
- **Paths**: scripts/bash/{create-new-feature,check-prerequisites,review-context}.sh; src/codexspec/**init**.py; tests/test_codex_integration.py or scoped installation regression tests.
- **Dependencies**: none
- **Covers**: REQ-002, NFR-001, NFR-002; **Plan**: P1
- **Test Scenarios**:
  - T02-S1: Fresh init creates directly executable entry points with source-identical bytes.
  - T02-S2: Updating existing non-executable managed copies repairs mode and preserves project-authored files.
  - T02-S3: Actual documented creation/prerequisite/review invocations run without an implicit Bash wrapper.
  - T02-S4: Supported package installation also produces executable entries; PowerShell/source-only files retain their applicable invocation contracts.
- **Verification**: CliRunner init plus subprocess direct execution; final packaging smoke in T07.

## P2: Review inventory

### T03 — Check Git collection and preserve selected identities/types

- [x] Repair both review resolvers and add contract regressions.
- **Paths**: scripts/bash/review-context.sh; scripts/powershell/review-context.ps1; tests/review_context_cases.py; tests/scripts/{bash,powershell}/test_review_context.py; scoped cross-platform regression file if needed.
- **Dependencies**: none
- **Covers**: REQ-003, NFR-002; **Plan**: P2
- **Test Scenarios**:
  - T03-S1: Default/staged/unstaged/untracked and committed-only inventories preserve existing scope and cleanliness.
  - T03-S2: Failed diff/ls-files producer, including partial output, returns structured non-success.
  - T03-S3: Failed completeness probes and object/parent reads reject rather than imply empty/complete scope.
  - T03-S4: All three submodule ignore-policy locations cannot hide selected changes across applicable selectors, root and merge commits.
  - T03-S5: Control/Unicode/space/newline paths and rename origins round-trip through JSON.
  - T03-S6: Slash-containing local/remote branch and remote names resolve correct SHA and base-vs-feature scope.
  - T03-S7: Same-named tags do not shadow branch identity; explicit full ref remains exact.
  - T03-S8: Historical symlink/binary/gitlink/deletion classification ignores later index/worktree material.
  - T03-S9: Current file-type replacements use actual current material.
  - T03-S10: Empty option values and invalid/oversized parent choices return structured errors; valid root/merge parent behavior remains.
  - T03-S11: Failure/success paths preserve repository files/index/refs/config and clean owned temporary inventory files.
- **Verification**: Existing and extended Bash/PowerShell resolver suites with actual Git objects and failure injection.

## P3: Commit and semantic inputs

### T04 — Fix selected-index and merge content recognition

- [x] Repair shared snapshot/prepared-tree consumers and extend runtime regressions.
- **Paths**: src/codexspec/commit_runtime.py; tests/test_staged_commit_cli.py; tests/test_commit_runtime_distribution.py; scoped runtime regression file as needed.
- **Dependencies**: none
- **Covers**: REQ-004, NFR-001, NFR-002; **Plan**: P3
- **Test Scenarios**:
  - T04-S1: Gitlink add/update/delete counts as content under all three ignore-policy locations.
  - T04-S2: Gitlink-only contentful merge requires analyzed message and finalizes to analyzed tree/parents.
  - T04-S3: Equal-tree merge preserves default message; empty non-merge rejects; ordinary staged file succeeds.
  - T04-S4: Failed quiet diff cannot return a snapshot.
  - T04-S5: Alternate-index analysis preserves original index bytes; existing hook/drift/recovery tests stay green.
  - T04-S6: Prepared-tree changed-path checking does not hide gitlinks; generated helper copies remain byte-identical.
- **Verification**: Real Git state and helper snapshot/commit requests; existing distribution and merge suites.

### T05 — Complete prescribed description diffs

- [x] Update authored commit-staged/pr/release-notes diff commands.
- **Paths**: internal/command_templates/sources/{commit-staged,pr,release-notes}.md; existing description template tests or scoped real-Git command tests.
- **Dependencies**: T04 for integrated validation
- **Covers**: REQ-005, NFR-002; **Plan**: P3
- **Test Scenarios**:
  - T05-S1: Mixed ordinary/gitlink staging is visible under all three ignore policies, including alternate index.
  - T05-S2: PR three-dot and release two-dot inputs include gitlinks without changing range endpoints.
  - T05-S3: Both generated hosts prescribe complete reads; user config/index and excluded working changes remain unchanged.
- **Verification**: Execute prescribed commands on real Git fixtures; regeneration/checks in T07.

## P4: Optional context and onboarding

### T06 — Correct checklist and onboard instructions

- [x] Change authored setup/prerequisite instructions and verify actual helper contracts.
- **Paths**: internal/command_templates/sources/{checklist,onboard}.md; tests/test_onboard_template.py; relevant prerequisite/template tests.
- **Dependencies**: none
- **Covers**: REQ-006, REQ-007, NFR-002; **Plan**: P4
- **Test Scenarios**:
  - T06-S1: Valid spec-only feature succeeds without optional plan/tasks; missing spec remains rejected by instructions.
  - T06-S2: Optional contexts come only from selected feature, with/without AVAILABLE_DOCS; require-plan/tasks callers still enforce prerequisites.
  - T06-S3: Initialized non-Git project permits in-place route only for literal worktrees:false; default/true reject before profile writes.
  - T06-S4: Missing initialization/failed routing never scaffolds profile or changes Git/config; instructions preserve scan/profile/no-staging boundary.
- **Verification**: Deterministic authored/generated contract checks plus actual prerequisite/worktree helper probes.

## P5: Delivery and complete gate

### T07 — Regenerate, validate and review the complete feature

- [x] Regenerate complete distribution/host/helper artifacts, run integration gates, map scenarios to tests, and prepare the complete target for isolated review.
- **Gate completion**: T07 completes only with the external, schema-validated complete PASS for the current target fingerprint, including the independent specialist. The checkbox records preparation; it does not substitute for that verdict. See verification.md for the external review-state location.
- **Paths**: templates/commands/; .agents/skills/; .claude/commands/codexspec/; .codexspec/scripts/; .github/workflows/ci.yml; this feature's tasks.md, issues.md and verification.md.
- **Dependencies**: T01–T06
- **Covers**: REQ-001–007, NFR-001, NFR-002; **Plan**: P4 regeneration; P5
- **Deterministic verification**: Existing renderer --write, normal selected-worktree installation/helper regeneration, --check-distribution and maintainer --check; syntax/lint/whitespace; relevant packaging tests; full pytest green baseline. Record commands, outcomes and native-platform gaps. Run complete-feature isolated review and validate machine results under implement-tasks; repair verified defects and rerun affected/full gates. Do not report completion without scenario coverage and a valid complete PASS.
- This is an integration/verification task; its behavior scenarios are owned by T01–T06. T02-S4 specifically maps to its package smoke.
- **Native Windows verification**: Use the existing GitHub Actions matrix. The mandatory JUnit report must contain three passing, unskipped cases: in-place PowerShell storage, delegated worktree parent, and delegated artifact parent junction rejection. Create Issue #87 before its linked draft PR and retain remote evidence against the actual tested revision.

### T01 follow-up — Default worktree allocation and redirects

- Independent review identified missing REQ-001 checks in the delegated Python
  helper. Paths: src/codexspec/worktrees.py and
  tests/test_runtime_reliability_worktrees.py, plus the native CI step.
- T01-S2 covers existing checkout directories (including empty ones) and selected
  baseline directories whose branch was removed. CLI cases cover absent/true
  isolation settings and preserve explicit continuation for a distinct identity.
- T01-S5 covers both the worktree storage parent and artifact parent, with local
  redirected-I/O models and mandatory native Windows junction execution.
- Six initial regression cases failed before the shared-helper correction.
  Current checks and the required new review are recorded externally; the earlier
  complete-feature fingerprint cannot certify these changed files.

## Coverage and Dependencies

| Plan / requirements | Tasks | Scenario coverage |
|---|---|---|
| P1 / REQ-001 | T01 | T01-S1–S7 |
| P1 / REQ-002 | T02, T07 | T02-S1–S4 |
| P2 / REQ-003 | T03 | T03-S1–S11 |
| P3 / REQ-004 | T04, T07 | T04-S1–S6 |
| P3 / REQ-005 | T05, T07 | T05-S1–S3 |
| P4 / REQ-006–007 | T06 | T06-S1–S4 |
| P5 / NFR-001–002 | T01–T07 | Integration and complete gate |

Dependencies are acyclic: T05 follows T04; T07 follows T01–T06. No unauthorized
or unmapped task. No unresolved product decision.

Component checkboxes record implemented code/instructions and mapped regression coverage. Platform skips are disclosed in verification.md. The external exact-target review result governs T07 acceptance without rewriting the target after review.
