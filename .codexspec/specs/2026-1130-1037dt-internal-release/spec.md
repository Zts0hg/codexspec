# Feature Specification: Internal Release Workflow

## Context and Goal

CodexSpec maintainers need one repeatable release entry that composes existing skills
and a deterministic publisher. The current script mixes upload/tag operations with
incomplete version bumping and fixed-message Git commits.

## Requirements and Acceptance

### REQ-001: Shared repository-only entry

**Sources:** NEED-001, CON-001

Provide Codex `$codexspec:release` and Claude `/codexspec:release`.
Both load one maintained procedure from the selected checkout.
Acceptance: generated Codex content matches its authored source; missing/stale output is
detected in repository checks. No release entry appears in public command metadata,
templates, installed user projects, wheel/sdist, or marketplace-exposed commands.

### REQ-002: Release preparation and composition

**Sources:** NEED-002, NEED-004, NEED-006

Route release writes into the appropriate managed workspace, verify merged main content,
and inspect current local/remote state before preparing mutations. Invoke release-notes
for text and commit-staged for every authorized commit, with the caller preparing staging.
Acceptance: the procedure names concrete inputs, gates and ordering for each operation.
No standalone publish script creates a commit or edits source version/marketplace files.

### REQ-003: Version consistency

**Sources:** NEED-003, NEED-005

Default selection increments the current patch while preserving major/minor. Explicit
versions take precedence. Keep pyproject, CLI, uv lock and installation inventory versions
equal before publishing. Marketplace retains the published predecessor until the new tag exists.
Acceptance: 0.7.30 -> 0.7.31 and 1.2.3 -> 1.2.4; an explicit 2.0.0 is respected.
Missing/malformed/inconsistent required version metadata blocks publication before upload.

### REQ-004: Publisher behavior

**Sources:** NEED-005, NEED-006

The publisher validates a clean workspace and distribution, builds the wheel and sdist,
checks package metadata, uploads them, then creates/pushes the tag only on success.
Production uses merged main content. TestPyPI performs validation/build/upload without
publishing production tags or marketplace metadata.
Acceptance: dirty state, invalid versions, unavailable remote state, existing production
tag, distribution/build/package-check/upload failures stop subsequent side effects.
Automatic bump and marketplace commit branches are removed.

### REQ-005: Exact-commit verification and finalization

**Sources:** NEED-002, NEED-006

Pass applicable local gates before each push and observe required CI/CD for that exact
pushed commit. Publish only after the version commit passes required remote checks.
Create a GitHub Release for the verified tag with generated notes; update marketplace
through commit-staged after that tag exists. Verify immutable tag identity, both online
archive hashes against uploaded files, installation from PyPI and both-host initialization.
Acceptance: missing/pending/failed checks cannot be described as success; a path-filtered
metadata update with no triggered workflow is reported as such.

### REQ-006: Recovery and repeat invocation

**Sources:** NEED-007

Retain the chosen version, release commit and artifacts after interruption. Before retry,
inspect Git, package-index files, GitHub Release and marketplace state. Skip only verified
completed operations; continue missing operations after validating prerequisites. Any
existing artifact/tag/release mismatch stops rather than replacing it.
Acceptance: partial upload does not trigger a tag; existing equal artifacts are not
uploaded twice; upload success plus tag-push failure resumes without another upload;
existing release/marketplace updates are compared before reuse. No overwrite, force push,
hook bypass or cleanup of unrelated changes occurs.

### NFR-001: One maintained procedure and internal-only resources

**Sources:** CON-001, CON-002

Keep workflow/recovery instructions in one internal reference, linked by host entries,
runbook and maintainer documentation. Deterministic invariants live in executable checks.
Tests use fake publishing tools and isolated repositories; development does not publish.

## Out of Scope

**Sources:** OUT-001

No release publication, version bump, or PR auto-merge as part of this implementation.
Generic public release-notes and commit-staged contracts remain unchanged.

## Traceability

| Confirmed entry | Coverage |
|---|---|
| NEED-001 | REQ-001 |
| NEED-002 | REQ-002, REQ-005 |
| NEED-003 | REQ-003 |
| NEED-004 | REQ-002 |
| NEED-005 | REQ-003, REQ-004 |
| NEED-006 | REQ-002, REQ-004, REQ-005 |
| NEED-007 | REQ-006 |
| CON-001 | REQ-001, NFR-001 |
| CON-002 | NFR-001 |
| OUT-001 | Out of Scope |

## Open Questions and Assumptions

No blocking questions or added product assumptions.
