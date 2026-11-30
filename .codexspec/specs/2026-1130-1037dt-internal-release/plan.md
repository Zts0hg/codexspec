# Implementation Plan: Internal Release Workflow

## Context and Scope

Implement design.md C1-C4 in Python 3.11+, Bash and Markdown using existing uv/pytest
and native skill generation. No production release, version bump, merge, push or new dependency.

## Phases

### P1: Read-only release checks and publisher

**Covers:** REQ-003, REQ-004, REQ-006; **Design:** C2, C3

Write behavioral tests first in `tests/test_release.py` using isolated local Git remotes
and fake network/build/upload programs. Implement `internal/release.py` and reduce
`publish.sh` to preflight/build/upload/tag. Verify canonical version selection, metadata
agreement, workspace/main/tag gates, archive correctness, online hash matching, TestPyPI
isolation, failure ordering and rejection of removed options.

### P2: Internal entry and enforced distribution boundaries

**Covers:** REQ-001, REQ-005, NFR-001; **Design:** C1, C4

Add authored release command, renderer/distribution allowlist support and generated Codex
entry. Change marketplace commands to the explicit public + compatibility file set.
Extend current maintainer, package and plugin tests; preserve public command count and
existing hook/helper paths. Add CI triggers for publishing/support files.

### P3: Complete procedure and consolidated guidance

**Covers:** REQ-002, REQ-003, REQ-005, REQ-006, NFR-001; **Design:** C1, C4

Write `internal/references/release.md`, covering concrete calls, workspace routing, skill
composition, version synchronization, local checks, exact-commit remote checks, GitHub
Release, marketplace, hash/install/init validation and state-based retry.
Replace duplicated runbook steps with a reference; update version convention with the
confirmed replacement. Update AGENTS/CLAUDE/constitution exception and repository layout.

### P4: Integrated verification and independent review

**Covers:** REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, NFR-001;
**Design:** C1, C2, C3, C4

Run targeted tests, renderer check, distribution check, full pytest, applicable lint,
build and package inspection, and strict documentation build. Perform dry scenario review
of the skill without publication. Freeze evidence, invoke isolated full-feature review,
repair substantiated findings and retain final reports.

## Plan-Level Decisions

Use temporary repositories with explicit test identity and sanitized Git environment.
Run tests with the selected worktree's environment/PATH. Never share a fixed inherited
pytest base directory with nested runners. Keep all test network publishing fake.
Validate both maintained source and generated output together.

## Risks

Partial upload recovery requires original matching archive bytes; tests must distinguish
missing files from HTTP errors and content mismatches. Plugin exposure is an explicit
list and must be checked for both additions and omissions.

## Coverage

| Requirement | Design | Plan |
|---|---|---|
| REQ-001 | C1, C4 | P2, P4 |
| REQ-002 | C1 | P3, P4 |
| REQ-003 | C1, C2 | P1, P3, P4 |
| REQ-004 | C2, C3 | P1, P4 |
| REQ-005 | C1, C4 | P2, P3, P4 |
| REQ-006 | C1, C2, C3 | P1, P3, P4 |
| NFR-001 | C1, C4 | P2, P3, P4 |
