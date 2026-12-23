# Implementation plan for local cleanup

## Context and goals

Implement the [design](design.md) for [S1–S13](spec.md) in this feature
worktree. Deliver complete local cleanup and faster verification without
handling original integration, remote removal or service management.
Use the project’s existing Git, Python, pytest and distribution tools.
Preserve the standalone helper, installation safeguards and published tag.

## Plan-level decisions

- **Baseline before edits.** The five affected suites combine installation,
  Git and review responsibilities. Record matched timing and inspect mixed
  cases before retiring any coverage. Comparing filenames alone would hide
  both independent checks and displaced costs. Covers: NFR-002. Design: E.
- **Synchronize once sources agree.** The helper ships in two copies and
  commands have derived entries. Generate templates and reinstall together
  after source changes. Running parity tests while the inputs are changing
  would give invalid failures. Covers: NFR-001. Design: E.

## Implementation phases

### P1. Establish evidence and test obligations

Covers: NFR-002. Design: E.

Measure the five affected groups in isolation with the locked Python 3.11
environment. Keep JUnit and elapsed durations. Map mixed local and remote
tests, handoff, installation and rule combinations by asserted behavior.
Use disposable repositories outside the checkout. Keep native platform
obligations. Check initial fixture state independently of refusal assertions.

### P2. Implement the local helper

Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-006, NFR-001, NFR-002. Design: B, C, D, E.

- **P2a** — Establish shared delivery checks and strict dispatch in
  `src/codexspec/cleanup_runtime.py`. For the revised S3, test ordinary,
  squash and rebase history, explicit user confirmation and the A/B case
  before updating the shared assessment and both inventories. Check that
  default branch changes alone do not invalidate the merge decision.
  Keep local preservation checks. Update the command and both installations
  in P3 and reverify in P4. Covers REQ-001, REQ-002 and REQ-006. Design B, D.

- **P2b** — Replace manual cache selection with directory inventory and
  removal under the lock. Keep independent publication and handoff checks.
  Test S4–S6 and S11. Covers: REQ-002, REQ-003, REQ-006. Design: B, C.
- **P2c** — Limit Git actions to verified local components. Account for
  worktree material, honor preservation and use checks, and remove remote
  operations. Test S1, S3, S7, S8, S10 and S11.
  Covers: REQ-001, REQ-002, REQ-004, REQ-006. Design: B, D.

P2b and P2c depend on the same delivery contract. Keep changes to shared
code coordinated. Apply P1's test classification while changing each behavior.

### P2d. Revise selection and local dependency checks

Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-006, NFR-001, NFR-002. Design: B, C, D, E.

Build on P2a–P2c after the fourth review. Change manual feature selection
to use the exact directory without reconstructing individual ownership.
Keep live approval checks and independent publication controls. Exercise
same-path clones, restored caches and partial removal. Resolve direct Git
dependencies in the helper and surface complex ones for offline agent checks.
Use real Git for the handoff and fast cases for repeated configuration rules.
Protect moved registrations and independent repositories. Separate safe
inventory from refusal to remove. Verify S4–S8, S10, S11 and S13.
The fifth review extends these checks to publication during a read,
restored refs, tracked submodules, detached operations and address rewrites.
Use the existing walk and return its safe results independently of removal.

### P3. Publish the assistant workflow

Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, NFR-001. Design: A, E.

Update the maintained command sources, shared instructions, review resources,
host help and localized guides. Exercise the follow-up branch path and
conflicts in disposable projects. Test selection, authorization, independent
approval of a commit, partial failure and recovery. Render distribution
templates, synchronize both host installations and verify parity and
installation metadata. Preserve authored records. After P2d, synchronize
the directory rule and offline assessment in both hosts and the guides.

### P4. Verify delivery

Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, NFR-001, NFR-002. Design: A–E.

Repeat matched measurements separately from heavy checks. Reconcile
case counts and time by behavior, trace hook and CI execution and report
platform limits. Verify the full suite, static checks, installation,
distribution, documentation and repository hygiene. Review the completed
change independently and preserve verification evidence. Carry forward
the four earlier verdicts. Reassess open findings against DEC-002 and
DEC-003, retaining checks for every unaffected safety requirement.

## Risks and verification

Unrelated fixture changes or concurrent heavy work can distort timings.
Use the same worker configuration and record load limitations. Retain real
positive and negative controls for recovery and delivery. Verify a rejected
operation leaves original files and refs intact. Cross-platform results
require native runners. Do not push or publish as part of measurement.

## Requirements coverage

| Spec requirement | Design component | Plan coverage |
| --- | --- | --- |
| REQ-001 | A, B, D | P2a, P2c, P2d, P3, P4 |
| REQ-002 | A–D | P2, P3, P4 |
| REQ-003 | B, C, E | P2b, P2d, P3, P4 |
| REQ-004 | A, D | P2c, P2d, P3, P4 |
| REQ-005 | A, E | P3, P4 |
| REQ-006 | A–E | P2, P3, P4 |
| NFR-001 | A, C, D, E | P2, P3, P4 |
| NFR-002 | E | P1, P2, P4 |
