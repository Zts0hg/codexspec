# Tasks: Distill Version Management

**Authority**: [plan.md](plan.md), [design.md](design.md), [spec.md](spec.md),
[requirements.md](requirements.md).
**Workspace**: 2026-1128-1127lt-distill-version-management.
No task authorizes remote writes or commits of this implementation.

## P1: Owned-profile commit runtime

### T001: Checkpoint and prepare only explicitly owned profile changes

- [x] Complete
- **Covers**: REQ-002, REQ-004, REQ-005; NFR-002.
- **Plan**: P1; Design C2/D1/D2.
- **Paths**: src/codexspec/commit_runtime.py; tests/test_distill_commits.py.
- **Depends on**: none.
- **Outcome**: distill-start/prepare protect original staging and yield an exact
  private analysis snapshot or a precise no-change/incomplete result.
- **Test Scenarios**:
  - S001: One owned new record prepares HEAD plus that record only.
  - S002: Owned update and deletion are included exactly.
  - S003: An unchanged invocation creates no preparation requiring an empty commit.
  - S004: Pre-existing staged/unstaged/manual profile edits are not adopted, including
    staged additions and rename destinations missing from the worktree.
  - S005: Unrelated staged and unstaged code remains unchanged.
  - S006: Expected-hash mismatch, changed HEAD/branch, concurrent index writes
    (including the validation-to-commit interval and same-path staged deletions
    before/after preparation) or changed unrelated staging
    rejects stale preparation while preserving bytes. A replaced native index lock
    retains the original index and the other writer's lock; recovery after that
    writer releases its lock preserves partial staging without duplicate commits.
  - S007: Escape, unsupported profile path, symlink, hardlink, redirected profile
    or transaction metadata directories, and pending integration state reject
    automatic submission safely.

### T002: Finalize, recover and clean up knowledge submissions

- [x] Complete
- **Covers**: REQ-002, REQ-004, REQ-005, REQ-006, REQ-007; NFR-001, NFR-002.
- **Plan**: P1; Design C2/D1-D3.
- **Paths**: src/codexspec/commit_runtime.py; `src/codexspec/__init__.py`;
  tests/test_distill_commits.py; tests/test_staged_commit_cli.py.
- **Depends on**: T001.
- **Outcome**: Strict distill-commit/close actions use guarded paths-only commits
  and preserve exact analysis, hooks, caller staging and completed commit identity.
- **Test Scenarios**:
  - S008: Submit the complete analyzed message through configured native hooks;
    the commit matches the prepared tree and only owned paths enter history.
  - S009: Partial unrelated staging survives successful finalization.
  - S010: Hook-formatted owned files require fresh preparation/message and then
    commit successfully; original stale input is rejected.
  - S011: A permanently failing hook leaves knowledge available and no false
    success response; another valid transaction can still run.
  - S012: Changed analysis/index/owned file is rejected before an unauthorized commit.
  - S013: A verified completed commit is not duplicated on a repeated request;
    ordinary and delegated interruption before index publication is recoverable.
    Completed add/update/delete replays and lost-response owner retries retain later
    caller removals, reverts and re-adds, including the original baseline bytes.
    Message-hook trailers retain both completed replay and publication recovery;
    a different submitted message cannot silently replace the recorded request.
  - S014: Closing deletes only its owned temporary preparation and preserves
    records and other checkpoints, including redirected transaction directories.
  - S015: Standalone isolated Python and CLI adapter accept the same action protocol
    without a persistent CLI prerequisite for the standalone path.

## P2: Invocation and recovery instructions

### T003: Integrate automatic-only submission into all callers

- [x] Complete
- **Covers**: REQ-001, REQ-002, REQ-003, REQ-005, REQ-006, REQ-007, REQ-008;
  NFR-001, NFR-002.
- **Plan**: P2; Design C1/C3/D3/D4.
- **Paths**: internal/command_templates/sources/distill.md,
  commit-staged.md, implement-tasks.md, pr.md; src/codexspec/profile.py;
  tests/test_distill_commit_templates.py.
- **Depends on**: T001, T002.
- **Outcome**: Automatic origin is explicit; per-invocation independent local
  submission is bounded and best-effort; manual control and caller results stay intact.
- **Test Scenarios**:
  - S016: Manual extraction/review explicitly avoids automatic staging/committing.
  - S017: Ambient development capture and all three wrap-up callers pass automatic
    origin and the selected workspace; existing trigger conditions remain.
  - S018: Recovery is limited to distill-content commits, refreshes changed input
    and analysis, stops retrying after the bound and continues the caller.
  - S019: Internal message preview and finalization do not recursively invoke distill.
  - S020: Delegated auto-dev retains the original capture binding across later
    content/staging changes, its owner token, preparation, analysis and
    commit-feature finalization rather than using ordinary direct finalization.
  - S021: No new push/publication is added; pr still generates descriptions.

## P3: Generated delivery

### T004: Synchronize templates, installed helpers and contexts

- [x] Complete
- **Covers**: REQ-001, REQ-002, REQ-003, REQ-005, REQ-007, REQ-008; NFR-002.
- **Plan**: P3; Design C4.
- **Paths**: templates/commands; .agents/skills; .claude/commands/codexspec;
  .codexspec/scripts/commit-staged-helper.py; .codexspec/installation.json;
  AGENTS.md; CLAUDE.md; tests/test_commit_runtime_distribution.py.
- **Depends on**: T003.
- **Outcome**: Distribution renderer and normal checkout-local installers produce
  consistent complete output without manual generated edits or global CLI changes.
- **Verification**: Fragment --check-distribution; maintainer-skill --check;
  byte-identical runtime tests; installation/package regression checks.
- **Test Scenarios**:
  - S022: Installed standalone helper executes a knowledge transaction with isolated
    Python; shipped copies match the authored runtime.
  - S023: Derived Claude/Codex commands carry the new behavior and retain unchanged
    manual-review, configured language and repository-only maintenance boundaries.

## P4: Final verification

### T005: Validate all scenarios and prepare the final review gate

- [x] Implementation and deterministic baseline complete
- **Covers**: REQ-001 through REQ-008; NFR-001, NFR-002.
- **Plan**: P4; Design C4.
- **Paths**: This feature's tasks.md, verification.md and required review evidence.
- **Depends on**: T001-T004.
- **Outcome**: Passing appropriate tests/lint/distribution checks and complete
  review input, with every scenario mapped to actual tests. The independent
  gate below is a separate mandatory completion condition.
- **Verification**: Targeted new suites; existing commit/workflow/installation
  regressions; full applicable pytest suite; ruff; distribution/maintainer checks;
  prepare raw evidence for the required independent gate. Record exact commands,
  outcomes and limitations.
- **No additional test scenarios**: This task executes and audits S001-S023.

## Coverage and Dependencies

| Plan item | Tasks | Scenario range |
|---|---|---|
| P1 / C2 | T001, T002 | S001-S015 |
| P2 / C1/C3 | T003 | S016-S021 |
| P3 / C4 | T004 | S022-S023 |
| P4 / C4 | T005 | Verification of all scenarios |

| Requirement | Tasks |
|---|---|
| REQ-001 | T003-T005 |
| REQ-002 | T001-T005 |
| REQ-003 | T003-T005 |
| REQ-004 | T001, T002, T005 |
| REQ-005 | T001-T005 |
| REQ-006 | T002, T003, T005 |
| REQ-007 | T002-T005 |
| REQ-008 | T003-T005 |
| NFR-001 | T002, T003, T005 |
| NFR-002 | T001-T005 |

Dependencies: T001 → T002 → T003 → T004 → T005. No unmapped tasks or open decisions.

## Mandatory Final Review Gate

After the implementation tasks and green deterministic baseline, run the isolated
complete-feature codexspec:review-code gate required by implement-tasks. Repair
verified defects under its rules and validate its strict result envelope and
maintenance companion. Only its supported terminal PASS establishes feature
readiness. Task checkmarks record implementation/baseline completion and do not
assert that this gate has passed. The gate result is stored outside the repository
under the existing review-state protocol. This remains the P4 completion condition.
