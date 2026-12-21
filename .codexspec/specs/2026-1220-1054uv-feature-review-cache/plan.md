# Implementation plan — Review caches by feature

## Context, goals and limits

Implement the [design](design.md) against the [updated specification](spec.md).
Keep working round storage and origin defenses. Replace the superseded
assumptions about cross-feature reuse and report comparison. Leave review
acceptance, integration and remote permissions unchanged. Use the existing
standard-library helper and isolated Git fixtures. No bulk migration or
changes to actual historical caches.

## Plan-level decisions

- Add failing examples before behavior changes. Existing successful fixtures
  frequently contain only a README on main. Supply verified integration in
  the positive cases and keep explicit unmerged and unknown controls.
  Otherwise success in those fixtures would reward an incorrect merge check.
- Verify the helper and command text separately before rendering the installed
  files. The helper ships verbatim and two commands include the same fragment.
  Centralizing generation avoids inconsistent deployed copies.
- Keep the existing implementation and formal review chronology. Revalidate
  old failures against the revised decisions. A superseded use case needs a
  documented disposition and independent verification.

## Implementation phases

### P1 — Round handoff

Covers: REQ-001, REQ-004, NFR-001; Design: A

Exercise published and work-only states in `tests/test_feature_review_cache.py`
before updating `src/codexspec/cleanup_runtime.py`. Verify exact identity during
active use, holds and retry. Retain the established work-only release behavior.
Record version context in the command guidance in P4.

### P2 — Attribution and merge evidence

Covers: REQ-002, REQ-003, NFR-001; Design: B

Use real Git branches in the same test module, `tests/test_review_cache_merge_policy.py`
and `tests/test_cleanup_runtime.py`.
Test the initial baseline, integrated feature, later unmerged work, retirement
and contradictory origin metadata. Reuse the helper’s local Git queries.
Make inventory and reinspection report the same scope and merge facts.
Remove dependence on comparing reports. Verify in-place legacy discovery.

### P3 — Authorized cleanup

Covers: REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, NFR-001; Design: C

Use P1 and P2 to classify work and results, including direct reviews
and older ledgers. Test the same merged cache with missing, active,
pending and held state. Require the same selection regardless of activity.
Use unmerged controls for every resource kind. Exercise standalone use
protection separately. Recheck exact identity, merge and authorization.
Apply the PR #98 selection in order, then test subsets, equal-content
neighbors, unknown files, empty directories and measured outcomes.

### P4 — Workflow contract and distribution

Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, NFR-002; Design: D

Start with failing command tests for the corrected scopes, versions, recovery
and cleanup contract. Update the four sources linked in component D and the
storage descriptions in `CLAUDE.md` and `docs/internal/repository-layout.md`.
Retain separate formal records. Render with
`python internal/command_template_fragments.py --write`, synchronize the local
installation for both integrations and verify distribution and generated
helper parity after runtime and instruction changes are both in place.

### P5 — Acceptance

Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, NFR-003; Design: E

Trace S1–S8 to executable tests. Run cleanup, Git, installation and review
template suites. Verify lint, formatting, typing, Markdown, distribution
and the full repository suite. Preserve failures and fixes in
[implementation.md](implementation.md). Once green, obtain independent
review, carry over unresolved checks and record the outcome in
[review-code.md](review-code.md). A fresh complete review and record
validation are required for acceptance.

## Risks and verification

The historical ledger can lose inferred ownership after deletion of its last
result. Exercise one unchanged grant through the whole batch, alongside
cases of ambiguous ownership and invalidated authorization. Check aliases,
mounts, missing objects and interrupted releases where supported. Disclose
platform checks unavailable locally.

## Requirements coverage

| Requirement | Phase and design component |
| --- | --- |
| REQ-001 | P1 (A), P4 (D), P5 (E) |
| REQ-002 | P2 (B), P3 (C), P4 (D), P5 (E) |
| REQ-003 | P2 (B), P3 (C), P4 (D), P5 (E) |
| REQ-004 | P1 (A), P3 (C), P4 (D), P5 (E) |
| REQ-005 | P3 (C), P4 (D), P5 (E) |
| REQ-006 | P3 (C), P4 (D), P5 (E) |
| NFR-001 | P1 (A), P2 (B), P3 (C) |
| NFR-002 | P4 (D) |
| NFR-003 | P5 (E) |
