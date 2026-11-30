# Confirmed Requirements: Internal Release Workflow

**Feature ID**: 2026-1130-1037dt
**Status**: Confirmed
**Last Confirmed**: 2026-11-30

## Authority

Only confirmed entries bind downstream work. The maintainer confirmed the complete
ten-item summary after revising NEED-003 to preserve the current major/minor version.
This feature builds release tooling; it does not authorize publishing a new release.

## Needs

### NEED-001: Repository-only release entry

- **Status**: confirmed
- **Statement**: Provide `codexspec:release` for releasing CodexSpec itself, with a native
  Codex skill and corresponding Claude command sharing maintained instructions.
- **User Evidence**: "采用 codexspec:release 命名，以及采用你建议的分工"; final summary confirmed.

### NEED-002: Complete release orchestration

- **Status**: confirmed
- **Statement**: Check release source/workspace/version state, prepare versions and notes,
  run checks, coordinate commits and pushes, wait for the exact commit's CI/CD, publish,
  create the GitHub Release, update marketplace metadata and verify the final result.
- **User Evidence**: Confirmed final NEED-002.

### NEED-003: Consistent versions with a reusable default

- **Status**: confirmed
- **Statement**: By default retain the current major and minor version and increment the
  patch version. Explicitly requested versions take precedence. Synchronize package, CLI,
  lockfile and project installation version metadata. Update marketplace versions only
  after the target tag is published.
- **Examples**: 0.7.30 -> 0.7.31; 1.2.3 -> 1.2.4.
- **User Evidence**: "默认保持大版本号与小版本号与当前版本一致，按补丁版本递增".
- **Supersession**: Replaces the fixed 0.7.x default in profile convention
  `Con-2026-1017-0958co-1-keep-release-series-at-0-7.md`.

### NEED-004: Compose existing skills

- **Status**: confirmed
- **Statement**: Invoke release-notes for CHANGELOG/release text and commit-staged for
  staged-change analysis and authorized commits. The release skill prepares inputs and
  sequences those operations without duplicating their responsibilities.
- **User Evidence**: Confirmed final NEED-004.

### NEED-005: Deterministic publishing script

- **Status**: confirmed
- **Statement**: publish.sh checks workspace, version consistency and distribution state,
  builds, uploads and publishes the tag. Failed preconditions stop execution. Remove
  automatic version bumping and internal version/marketplace commit branches. Preserve
  TestPyPI validation.
- **User Evidence**: Confirmed NEED-005 and clarification that script branches are removed,
  rather than merely avoided in skill instructions.

### NEED-006: Ordered publication and observable completion

- **Status**: confirmed
- **Statement**: Release merged main content. Pass applicable local checks before each push;
  observe the pushed commit's triggered CI/CD to completion. Publish packages before tags
  and tags before marketplace references. Verify tag identity, online archive hashes,
  installation from PyPI and initialization. Report no triggered workflow separately from
  passing CI.
- **User Evidence**: Confirmed final NEED-006.

### NEED-007: Continue interrupted releases using actual state

- **Status**: confirmed
- **Statement**: Preserve completed steps, report the failed step and remaining work, and
  inspect Git/PyPI/GitHub Release/marketplace state before resuming. Avoid duplicate
  operations; never overwrite published releases, force-push or bypass failing checks.
- **User Evidence**: Confirmed final NEED-007.

## Constraints

### CON-001: Internal distribution boundary

- **Status**: confirmed
- **Statement**: Do not register a public command or ship the release entry/helper/reference
  in public templates, wheel/sdist, init output or the marketplace's exposed commands.
  Verify this boundary in repository checks before user installation.
- **User Evidence**: Confirmed final CON-001.

### CON-002: One maintained release procedure

- **Status**: confirmed
- **Statement**: Consolidate the existing release runbook into the skill's reference
  material. Update maintainer documentation and script instructions to the same procedure.
- **User Evidence**: Confirmed final CON-002.

## Out of Scope

### OUT-001: Tooling delivery, no publication or automatic merging

- **Status**: confirmed
- **Statement**: Deliver the internal skill, script adjustments, documentation and
  verification. Do not publish a version or add automatic PR merging in this feature.
- **User Evidence**: Confirmed final OUT-001.

## Applicable Background

- `2026-0813-1143el-release-notes/requirements.md`: generic release-notes remains a
  process-agnostic generator with no Git mutation or publication.
- `2026-1013-1133ii-codex-docs-maintenance/requirements.md`: dual-host maintainer entries
  share maintained source and remain outside init.
- `2026-1003-204985-feature-worktrees/requirements.md`: feature isolation and maintenance
  routing preserve unrelated checkouts.
- Constitution: local pre-push gates and exact-commit remote observation.
- Existing release runbook: version synchronization, guarded commits, distribution checks,
  publication ordering and recovery; consolidated by CON-002.
- Maintainer-validation constraint: validate internal mechanisms before user installation.

## Open Questions

None.

## Confirmation Log

### 2026-11-30

- Summary: NEED-001..007, CON-001..002, OUT-001.
- Revision: NEED-003 preserves current major/minor instead of fixing the series at 0.7.x.
- Clarification: NEED-004..006 include removing script-owned bump and commit branches.
- User confirmation: "确认".
- Confirmed entries: NEED-001..007, CON-001..002, OUT-001.
