# Implementation Plan: Tool Runtime Reliability

**Inputs**: [requirements.md](requirements.md), [spec.md](spec.md), [design.md](design.md)
**Status**: Ready for tasks
**Workspace**: `2026-1130-1529r2-tool-runtime-reliability`

## Context, Goals, and Boundaries

Implement the approved design's seven existing tool repairs. Use Python 3.11+,
pytest, Bash 3.2-compatible shell and existing PowerShell 7 fixtures. Keep authored
command sources and regeneration separate from derived files. No new public
command, dependency, production change, push, publication or merge is included.

## Phases

### P1: Feature allocation and installed permissions

Add failing real-Git collision, failed checkout, redirected-storage and direct
installed-invocation regressions, then repair both create-new-feature scripts,
tracked Bash entry modes and the init copy loop. Exercise in-place opt-out plus
the retained worktree delegation. Verify fresh and updated managed files and
preservation of project-authored records.
**Covers**: REQ-001, REQ-002, NFR-001, NFR-002;
**Design**: Feature-creation scripts; Installed entry-point delivery.

### P2: Complete review inventory and ref/type handling

Extend existing shared review fixtures for failed producers/probes, exact control
paths, ignored submodules, slash/tag ref cases, historical and current type
changes, invalid values and parent bounds. Repair Bash and PowerShell collection,
ref resolution, error propagation and object classification. Preserve public
schema/display compatibility while using full refs internally.
**Covers**: REQ-003, NFR-002;
**Design**: Bash and PowerShell review inventory.

### P3: Staged/merge content and downstream semantic inputs

Add selected-index regressions for gitlink add/update/delete, all ignore-policy
locations, contentful/history-only merge finalization, failed Git reads and
prepared-path ownership. Repair commit_runtime.py without changing guard policy.
Correct authored staged, PR and release-note diff commands; execute equivalent
commands on mixed ordinary-file/gitlink fixtures for all three policies.
**Covers**: REQ-004, REQ-005, NFR-001, NFR-002;
**Design**: Shared staged-commit runtime; Authored command sources.

### P4: Checklist/onboard instruction contracts and regeneration

Correct authored checklist path-only invocation, specification checks and missing
AVAILABLE_DOCS handling; clarify onboard opt-out and scaffold order. Verify actual
prerequisite/helper behavior for optional plans and no-Git on/default/off cases.
Regenerate complete templates, both host trees and commit helper copies using
the existing maintainer renderer/normal installer within this workspace.
**Covers**: REQ-006, REQ-007, NFR-001, NFR-002;
**Design**: Authored command sources and generated host entries.

### P5: Integration, distribution and independent review

Run all targeted suites, source/distribution consistency checks, lint and the full
suite before review. Build artifacts and exercise installed permissions using the
existing packaging approach. Run native PowerShell cases when runtime is available;
report unsupported native checks separately and do not replace them with source
assertions. Map every task scenario to executed tests. Invoke the complete-feature
isolated code-review gate, resolve verified defects and repeat under its rules.
Record results and remaining native-platform limitations in verification.md.
**Covers**: REQ-001–007, NFR-001, NFR-002;
**Design**: Regression and distribution checks; Risks and Verification Boundaries.

## Dependencies and Plan-Level Decisions

P1–P3 can be developed independently at code level, but a single implementer
processes tasks in document order. P4 regeneration follows all source edits;
P5 depends on P1–P4. Preserve one output workspace and original caller state.

Use test-first repairs for executable code under implement-tasks. Existing
downstream regression fixtures are evidence and can be adapted, not copied as
project-dependent upstream tests. New tests use synthetic project names and
explicit identities, with temporary repositories outside any checkout.

Reuse the source checkout's available Python interpreter only with explicit
workspace source import/PATH selection, or create a worktree-local environment.
Do not reuse a relocated editable environment that imports another checkout.
No remote action is needed for local validation.

## Verification Commands

- Targeted pytest: scripts Bash/PowerShell, staged commit and distribution,
  init/Codex integration, onboard/checklist/description templates, and new
  scoped runtime-reliability tests.
- `python -m internal.command_template_fragments --write` where supported by its
  existing CLI, then `python internal/command_template_fragments.py --check-distribution`.
- `python -m internal.maintainer_doc_skills --check`.
- `ruff check` for changed Python, `bash -n` for changed shell, `git diff --check`.
- `pytest` full suite; existing build/installation smoke gates for wheel/sdist.
- Complete-feature review: `$codexspec:review-code --feature <feature-dir>`.

The implementer must record exact selected executable commands and exit codes;
the entries above specify check intent, not a claim of execution. An unavailable
required native verification remains a disclosed gap and cannot be labeled passed.

## Risks

Cross-platform native failure injection and symlink/reparse behavior can differ.
Derive tests from real platform contracts and retain existing safe skips. Do not
fix a failing test by dropping its behavioral obligation. Regeneration may reveal
unrelated baseline drift; attribute it before changing scope.

## Coverage

| Requirement | Plan | Design |
|---|---|---|
| REQ-001 | P1, P5 | Feature creation |
| REQ-002 | P1, P5 | Installed delivery |
| REQ-003 | P2, P5 | Review inventory |
| REQ-004 | P3, P5 | Shared staged runtime |
| REQ-005 | P3, P4, P5 | Description inputs |
| REQ-006 | P4, P5 | Checklist instructions |
| REQ-007 | P4, P5 | Onboard instructions |
| NFR-001 | P1–P5 | Source-derived delivery and regression checks |
| NFR-002 | P1–P5 | Original state and compatibility contracts |

No unresolved user decision.
