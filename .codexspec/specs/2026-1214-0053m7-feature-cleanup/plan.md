# Implementation plan for feature cleanup

## Context and scope

Implement the [design](design.md) against the [specification](spec.md) in the
selected feature checkout. Deliver automatic, round-specific reclamation and
authorized, repository-scoped assistance. Preserve existing evidence and review
quality. Exclude automatic feature integration, broad pruning, new user settings,
global scans, product release and operations on real user resources.

## Plan-level decisions

Use Python 3.11+, Git and the existing pytest harness. Build independent checks
before destructive operations and test with real disposable repositories and
local bare remotes. Negative controls must demonstrate unchanged state, including
caller staging. This costs more than mocked success cases but verifies actual
Git behavior. Keep fixtures outside the checkout. Generate installation outputs
only after the authoritative sources agree. Follow the constitution's self-bootstrap
rule and validate distribution before treating the work as deliverable.

## Implementation phases

### P1. Establish inspection and round ownership

Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-009, NFR-001, NFR-002; Design: C2, C3, C4, D1, D2

Start with failing isolated runtime cases. Implement portable helper dispatch,
clean repository discovery, read-only scoping, cache location, ownership records
and per-round finalization. Verify independent rounds, unavailable evidence,
explicit retention, replay, unsafe paths, stale inputs and measurable cleanup.

### P2. Check local state and authorize selected mutations

Covers: REQ-003, REQ-004, REQ-005, REQ-006, REQ-007, REQ-009, NFR-001; Design: C1, C4, C5, D2, D3

Extend red tests to old cache layouts, results and logs, hidden edits, ignored
assets, dirty staging, protected worktrees, missing components and local history.
Implement the inventory and one-target execution checks. Verify approved deletion,
refusal, stale approval, branch-only retention, explicit discard and recovery.

### P3. Verify remote branch identity separately

Covers: REQ-006, REQ-008, REQ-009, NFR-001; Design: C1, C6, D3

Exercise a local bare remote with a symbolic default. Implement explicit remote
observation and authorized, conditional deletion. Test missing or changed
objects, unauthorized and unmerged targets and unaffected refs. Do not access
real remotes for these checks.

### P4. Connect both assistant hosts and review callers

Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, REQ-007, REQ-008, REQ-009, NFR-001, NFR-002; Design: C1, C2, C3, C4, C5, C6, D1, D2, D3

Add workflow contracts and scenario walkthroughs. Update maintained command
sources and review standards for ownership, caller handoff, informed choices,
preservation, verification, reporting and retry. Wire the runtime into normal
installers, metadata and plugin output. Update registration, catalogs and user
documentation. Exercise translated Codex and Claude behavior without a CLI.
Verify the previous caller and current planner against the same target bundle,
including the committed customization in DEC-003 and changed-file protection.

### P5. Keep distribution and published references valid

Covers: REQ-003, NFR-002, NFR-003; Design: C2, C7, D2

Test a released menu that predates the new command, an invalid published
selection, and a development bundle missing its helper. Implement separate
checks and update the release reference. Render templates and regenerate this
checkout's initialized artifacts. Verify real wheel and source archives, pinned
selection and new installed command set. Leave marketplace and versions intact.

### P6. Verify delivery and independent review

Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, REQ-007, REQ-008, REQ-009, NFR-001, NFR-002, NFR-003; Design: C1, C2, C3, C4, C5, C6, C7, D1, D2, D3

Run focused regressions, distribution checks, maintainer checks, static checks,
documentation and full pytest coverage appropriate to the shared boundary.
Freeze the verified inputs, invoke complete independent review, verify and
repair findings, and recheck both human records. Preserve blocked outcomes.

## Verification and risks

Check S1–S16 with successful and adverse cases. Compare filesystem and Git facts
before and after operations. Include authorization changes mid-sequence and
a realistic example with unique ignored files and a live path dependency.
Distinguish scenario inspection from executed results. Report platform limits.
The release checks must reject bad tags even when a full suite would run.
Keep all generated copies traceable to maintained files.

## Requirements coverage

| Specification | Plan | Design |
| --- | --- | --- |
| REQ-001 | P1, P4, P6 | C3, D1 |
| REQ-002 | P1, P4, P6 | C3, D1 |
| REQ-003 | P1, P2, P4, P5, P6 | C1, C2, C4, D2 |
| REQ-004 | P1, P2, P4, P6 | C1, C3, C4, C5, D1, D3 |
| REQ-005 | P2, P4, P6 | C1, C4, C5, D2 |
| REQ-006 | P2, P3, P4, P6 | C1, C2, C4, C5, C6, D2, D3 |
| REQ-007 | P2, P4, P6 | C1, C4, C5, D3 |
| REQ-008 | P3, P4, P6 | C1, C6, D3 |
| REQ-009 | P1, P2, P3, P4, P6 | C1, C2, C3, C4, C5, C6, D2, D3 |
| NFR-001 | P1, P2, P3, P4, P6 | C1, C2, C3, C4, C5, C6, D1, D3 |
| NFR-002 | P1, P4, P5, P6 | C1, C2, C3, C7, D2 |
| NFR-003 | P5, P6 | C7 |
