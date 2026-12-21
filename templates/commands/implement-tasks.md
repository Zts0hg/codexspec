---
description: Implement tasks.md, run tests and independent review, and repair verified issues.
argument-hint: "[tasks_path] | [spec_path plan_path tasks_path]"
handoffs:
  - agent: claude
    step: Execute implementation tasks from the task breakdown
---

# Task Implementer

## Language Preference

Read `.codexspec/config.yml`. Two independent language controls apply (each falls back to `language.output`, then English):

- **Interaction language** (`language.interaction`): language for all conversation with the user — questions, explanations, status messages, and `codexspec` CLI terminal output.
- **Document language** (`language.document`): language for generated artifact files (requirements/spec/plan/tasks).

Converse in the interaction language and author artifacts in the document language. Apply the project's translation standard to both: translate by meaning (not word-for-word), keep English for terms with no good native equivalent, and write as if originally in that language.

## Expression Standard

Write for a reader who cannot see your working context. Apply these rules to every document, review, report, commit message, diagnostic and reply.

- **Write for the reader at hand-off.** Every reference must resolve without access to this session: no session-only identifiers or section numbers, no narration of what changed during the conversation, no arguments with absent reviewers. State current reality and cite committed, reachable sources.
- **Preserve every proposition.** Before summarizing or trimming, list the facts a passage carries: actors, conditions, ordering, modalities (must, never), negative guarantees, and consequences. Remove only reasoning transcripts, repetition, and decoration. Shorter is not clearer if any fact is lost.
- **State what the surface requires.** Diagnostics name what failed, which rule was violated, and the correction. Problem reports carry the defect, its location, its impact, and the evidence. Decisions record the alternatives they beat. Rejections give the reason in one line. Shipped work is described in the present tense; plans and open questions are labeled as such.
- **Define terms before relying on them.** Prefer the concrete rule, field, or behavior over a coined label. Use plain language for project-specific terms and other terms the reader may not know. At first use, explain what each means and what it does in this situation. Use the same name for the same thing throughout.
- **Be honest, not agreeable.** Verify claims before accepting them; fix or rebut on technical grounds. One substantiated blocker is worth more than a list of nitpicks. When a decision is needed, present only viable options, recommend one, and state the real difference between them.
- **Declare what is binding.** Say explicitly which instructions are hard requirements and where judgment is required. Keep one explanation in one place and link to it, but keep at the point of use the contract a reader needs there.

When discussing requirements, asking for a decision or seeking confirmation at any stage, make each request clear enough to answer the first time. Follow the command's rules for when to ask and when to proceed without interaction.

- **Check the decision.** Start from the user's goal and prior decisions. Before asking, verify the facts and assumptions behind each option using available evidence. Resolve what you can independently. State any remaining uncertainty that matters. Treat examples as illustrations unless the user asks for that behavior. Keep required approvals and ask only for decisions or missing information that require the user. Separate independent decisions and settle prerequisites first.
- **Connect the facts to the question.** State the relevant goal or prior decision. Explain who does what, under which conditions, what follows and why a choice is needed now. Name the actual object or action wherever a pronoun or shorthand could mean two things. Include the context in the request the user sees, even in a choice dialog.
- **Show what changes.** Ask simple questions directly. When options are easy to confuse, put each in the same concrete situation and say what the user could do or would see. State what stays the same if it might seem to differ. Explain material costs, limits and why you recommend one outcome. Do not force a fixed format.
- **Check the wording before sending.** Read only what the recipient will see. Can they tell why you are asking, what to decide and when the answers would lead to different results? Anticipate the first clarification they might need. If the answer matters to the decision, include it and rewrite before sending.
- **Make each confirmation item stand alone.** Spell out the relevant conditions, affected object, action, exceptions and consequences alongside any ID. Distinguish settled decisions, pending choices and assumptions.

## Workspace Routing Before Writes

This section governs the location of every later file, index, branch, and commit mutation.
Record `SOURCE_ROOT` as the explicitly selected checkout (otherwise the invoking checkout) before
changing working directories. Read its `.codexspec/config.yml`: `workflow.worktrees` defaults to
on; only the literal boolean `false` disables it. Configuration remains checkout-local. Read-only
inspection keeps its original source target and does not create a worktree merely to read files.

- With `CODEXSPEC_AUTO_DEV_DELEGATION`, use the dedicated worktree supplied by auto-dev as
  `OUTPUT_ROOT` throughout. `blueprint` and `auto-dev` themselves retain their existing fixed branch
  `codexspec/auto-dev` and worktree `worktree-for-codexspec-auto-dev`; they always use the new shared
  `<repository-name>-codexspec-worktrees` parent, irrespective of the ordinary isolation switch.
- With ordinary isolation disabled, `OUTPUT_ROOT` is `SOURCE_ROOT` and existing in-place behavior
  applies. `codexspec init`, both first-time setup and installation updates, is explicitly exempt:
  it operates on its selected checkout regardless of this switch.
- For a new ordinary feature (`specify` or another feature-creation entry), invoke the
  installed platform create-new-feature script or `codexspec _worktree-helper create --name
  <short-name>` before the first artifact write. Parse returned JSON rather than evaluating shell
  output. `workspace`, `feature_dir`, and `requirements_file` are absolute paths; `branch` is the
  full `<feature-id>-<feature-name>`. Set `OUTPUT_ROOT` to that workspace.
- For an existing ordinary feature, resolve its explicit feature path/name first, otherwise its
  current feature branch, using `codexspec _worktree-helper resolve --feature <full-feature-name>`.
  Reuse that returned worktree. Do not silently pick another feature or create a replacement
  from main. If an explicit feature path names another checkout, use that checkout's configuration
  and preserve the identity of its documents and code.
- For standalone project-level writes without a selected ordinary feature, use
  `codexspec _worktree-helper route` from `SOURCE_ROOT`. An active feature workspace is reused;
  otherwise the helper uses `worktree-for-codexspec-maintenance`. Use the returned absolute
  workspace as `OUTPUT_ROOT`. Revalidate both source and destination rather than interpreting an
  arbitrary existing directory as a managed workspace.

When creation is interrupted, retain the returned `branch` and `workspace` even in an error
response. Resume the same identity with `codexspec _worktree-helper create --feature
<full-feature-name>`; a `creating` response from resolve requires this recovery step before
merge verification. A new `--name` request never adopts an existing identity after a random
name collision; report that collision and retry a new identity only for a genuinely new feature.

A `ready` response is required before writing feature artifacts or continuing development. Exit
status 3 with `merge_requires_resolution` or `merge_requires_verification` is a preparation handoff,
not success. Resolve and stage conflicts only in the returned worktree. Leave a pending
merge uncommitted. Run the project's required checks against the prepared files, then take a
`codexspec _commit-staged-helper snapshot` in that worktree with its original index (no inherited
GIT_INDEX_FILE). For a contentful merge, invoke `/codexspec:commit-staged -p` on that exact
snapshot and retain its complete message. Describe changes as integrated changes; do not attribute
all incoming code to conflict resolution. If the snapshot contains `default_message`, the merge
only connects history: keep its message unchanged by supplying `message: null`.

Call `codexspec _worktree-helper finish --feature <full-feature-name> --verification <json-file>`
(use `worktree-for-codexspec-maintenance` for maintenance preparation). The JSON contains the
verified `head`, staged `tree`, `checks` entries with `command` and integer `exit_code`, and,
for a pending merge, the complete `analysis` snapshot and `message`. The finish helper rechecks
and commits the same index. Never commit the pending merge directly or bypass a rejected snapshot.
If recovery finds the commit already created, verify its current HEAD/tree and submit head/tree/checks
without a new message. Never claim checks ran when they did not. If conflicts or checks cannot
be resolved, stop and retain the same identity; do not create a second feature to bypass preparation.
Fetch warnings indicate potentially stale remote information, not permission to bypass checks.

Initial fixed auto-dev/blueprint workspace creation follows the same pending handoff. If acquisition
or blueprint setup exits 3 with `merge_requires_resolution` or `merge_requires_verification`, use
its returned `workspace`, resolve/stage/check/analyze as above, and call
`codexspec _worktree-helper finish-initial --verification <json-file>`. Retry the original setup
only after `ready`. The helper excludes active auto-dev owners and retains interrupted preparation.

Every mutating tool call and later SDD invocation must explicitly use `OUTPUT_ROOT` or paths inside
it. Before each file write, verify real filesystem containment: refuse symbolic links in the
output path and existing destination files with multiple hard links. A lexical path beneath
`OUTPUT_ROOT` alone does not establish isolation; never write through a link into another checkout.
A `cd` in one shell subprocess does not change the agent's later tool working directories.
Carry the same absolute workspace across stage handoffs. If required installation assets are
absent in a new worktree, run normal installation explicitly against that destination, preserving
existing project-authored files; stop if the required runtime or setup is unavailable.

Preserve input provenance: artifact-only reviews/reverse specification can read `SOURCE_ROOT`
while writing reports to `OUTPUT_ROOT`; their artifact containment checks apply to `OUTPUT_ROOT`.
Source edits and executable checks use the selected feature workspace. `commit-staged` preview
reads the original index; execution must stop if routing would substitute a different index or
mutate the protected main checkout. Do not copy, stash, stage, reset, or discard caller-owned changes
to make routing appear successful. Report an incompatible input/workspace and the required target
instead. Existing command-specific prohibitions still apply.

For configuration edits, decide routing from `SOURCE_ROOT`'s setting, then read and modify the
configuration in `OUTPUT_ROOT`. A bare toggle uses the destination's value. Report the exact path
and explain that other checkouts receive the setting through Git integration; do not add a shared
override or imply immediate changes to main's effective value. Completion retains worktrees; it
does not automatically merge to main or delete them. Any occupied path, invalid identity, failed
creation, or unusable baseline is an explicit stop, never permission to fall back to main writes.

## Historical Specs Before Decisions

Use the CodexSpec Historical Specs guidance to prepare relevant background from
`.codexspec/specs/` before substantive judgments or questions. Select related
features and trace earlier and later confirmed decisions; read requirements first,
then design, plans, or implementation evidence as the current scenario needs.
Reuse sufficient background; supplement it when scope, evidence, or judgment needs
change. Explain specific unresolved differences in concise questions instead of
asking the user to reconstruct known history.

The latest explicit user decision takes precedence over historical specs. History
does not silently change current requirements, broaden the selected target, or
override this command's write permissions or staged-only input restrictions.
When a confirmed decision changes current requirements, use the owning requirements
workflow to record it without asking the user to decide the same matter again.

## Feature Resolution

Resolve the feature in this order:

1. Use an explicit path from `$ARGUMENTS` when it identifies a `tasks.md` file
   or feature directory.
2. Otherwise match the current branch, which must use the timestamp format, to
   `.codexspec/specs/<branch>/`.
3. If no unique feature can be resolved, ask the user to select one. Never
   silently select the latest workspace.

Derive all artifact paths from the selected feature directory. All
implementation-side output belongs to that workspace.

## Input Documents and Authority

Read:

- `requirements.md`
- `spec.md`
- `design.md`
- `plan.md`
- `tasks.md`
- `.codexspec/memory/constitution.md` when present

Authority order:

1. Confirmed entries in `requirements.md`
2. `spec.md`
3. Constitution and verified repository facts
4. `design.md`
5. Approved `plan.md`
6. `tasks.md`

A legacy feature may have no `design.md`; when it is absent, proceed with `plan.md` as the design-and-plan authority.

When `requirements.md` is absent, use legacy spec-only mode. Treat `spec.md` as
the temporary highest feature authority and state that fidelity to the original
discussion cannot be verified.

## Role

You are an **autonomous implementation agent**. Your responsibility is to execute all tasks in the task list systematically until completion.

## Continuous Feature Records

After resolving the feature and checking authoritative inputs, read existing
implementation.md and review-code.md before appending. Use the installed
implementation-template.md and review-code-template.md under
.codexspec/templates/docs/ for missing files; in a plugin-only invocation use
host-resolved ${CLAUDE_PLUGIN_ROOT}/templates/docs/ when available. If templates
are unavailable, follow this section's complete content contract, never discard
existing records or write outside the resolved feature directory.

Write for a reader who needs to understand the change without a cache or chat.
Quick notes are fine during execution. Capture what affects a decision, verification,
risk or recovery. In implementation.md explain what changed, why, how it was
checked and what remains. In review-code.md keep the evidence and conclusions
of each review round. Link to details instead of retelling the same story.

A commit, pull request, pause or new conversation does not reset acceptance.
Resume the same feature history through the final complete review. An ordinary
exploratory review remains read-only and does not update feature documents.

Keep one continuous feature history separate from the external review runtime
ledger. Do not group history by command invocation. Do not repeat completed
implementation solely because the command is invoked again. Reconcile task
progress with current code and verified evidence, then resume unfinished work. New requirements, defects or changed code may require targeted
work and re-verification. Retain the highest existing round and event identifiers;
continue from them without renumbering or duplicating an already recorded event.
Disclose missing pre-adoption or interrupted history; no bulk backfill is required.
Never invent findings, attempts, verification or verdicts.

Keep current delivery status and attributed review/verification summaries at the
top of implementation.md. Keep latest review round, complete/incremental scope,
reviewed code state and actual verdict at the top of review-code.md. Until a
review occurs, say not performed; do not populate a guessed PASS. Later changes
make an older result historical, not proof of current acceptance.

Record initial implementation and subsequent repair batches chronologically.
Initial work may use existing task groups; optional task/feature indexes contain
links rather than duplicate evidence. Repair batches and review rounds are not
one-to-one. Identify a problem by round plus original finding ID, not the local
finding ID alone. Independently verify repeated-problem relationships before
linking later IDs to the original; distinguish newly discovered problems and
attribute a regression to a repair only with evidence.

Use unique stable ASCII anchors and relative Markdown links between source
round/finding, implementation treatment and later re-review. Keep problem summary,
action and outcome readable in implementation.md. A formal report may carry
separate archival navigation outside its preserved report body; do not edit the
reviewer's conclusion to add a response or retroactively change FAIL to PASS.

Record significant events as they happen under the appropriate heading.
Extend a related entry when useful. Keep these facts where applicable.

- For initial work and important deviations, record affected tasks, actual
  changes, technical basis and authoritative decision links.
- For each review attempt, keep its continuous round identity, scope, reviewed
  state and evidence as specified below. Retain unavailable, interrupted or
  malformed attempts as such, without fabricating a formal verdict.
- For each treatment, record the source problem, independent verification,
  actual repair, significant failed repairs, actual verification and outcomes,
  refutation evidence, maintenance dispositions, pending decisions and later
  re-review links.
- At verification milestones and stops, record actual checks and commands, covered
  scenarios, skipped or unavailable checks and reasons, remaining work and recovery context.

Validate the current invocation's original defect result and maintenance companion
under 7.2 before archiving. Never parse the accumulating history as one fresh
result or use it as a substitute for fresh review evidence.

Preserve the six-section human report once per formal round in review-code.md.
Keep its wording and verdict, adjusting heading depth only. Separate the two
machine blocks even when embedded in a single message with the report.
Keep full JSON in the external review store under the existing storage and
recovery rules. Do not append duplicate component reports, raw verification logs,
per-entry inventories or command receipts. Outside the report, identify the source
round and reviewed fingerprint when established. Add only necessary unique facts
from validated results and primary or specialist evidence, with their source
identity. Include distinct limitations and the origins of maintenance and
follow-up obligations.
Keep review-cache paths or links out of all feature documents, including
commands, footnotes, quoted diagnostics and archived reports. Locate records
outside the report via the existing runtime store. Keep any temporary lookup
out of commits and have its owner remove it after use. Preserve retained evidence.

For a new report containing a locator, request a portable rendering from the
same evidence without rerunning the review or changing its conclusions. For
earlier rounds of this active feature, remove only the locator, retaining
substantive wording, attribution and verdict. If a reference stood in for
evidence, restore the verified facts with attribution outside the report.
If fidelity cannot be established, preserve the original, disclose the gap
and keep delivery incomplete. Do not migrate unrelated feature histories.

On resumption, reconcile older inline payloads against the preserved reports and
available source evidence. Remove a redundant copy only after preserving every
necessary fact and its attribution. If fidelity cannot be established, protect the
original, disclose the gap and follow the recovery rules in 7.5 and 7.7.

Keep requirement/design changes in their owning artifacts and reference them.
Continue task checkboxes in tasks.md and link existing issues.md for detailed
blockers. Do not copy the architecture, complete task list or every command/edit.
If records are unreadable, redirected or inconsistent, do not overwrite them to
restart; preserve available evidence, report the specific gap and keep delivery
incomplete. Obey the workspace path/link checks on every write.

## Instructions

### 1. Prerequisites

Before starting, verify that `spec.md`, `plan.md`, and `tasks.md` exist in the
resolved workspace. Stop if tasks conflict with higher-authority artifacts
instead of silently implementing the conflict.

### 2. Tech Stack Detection

Identify the project's technology stack:

1. Check `plan.md` for defined tech stack
2. Verify with project files: `package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, etc.
3. Determine conventions: source directory, test directory, test command, package manager

### 3. TDD Workflow (Per Task)

For **each task**, determine the workflow based on task type:

#### Implementation Tasks (code that needs testing)

1. **Red - Write Test First**
   - Write unit tests that define expected behavior
   - Tests should fail initially (no implementation exists yet)

2. **Green - Implement to Pass**
   - Write the minimum code necessary to make tests pass
   - Follow the technical plan and constitution guidelines

3. **Verify - Run Tests**
   - Execute all relevant tests
   - Ensure new tests pass and no existing tests break
   - If a test stays red across several green attempts, a fix reddens a previously-passing test, or you catch yourself guessing: stop patching and follow **Systematic Debugging Escalation** (below)

4. **Review & Refactor**
   - Check for bugs, edge cases, security issues
   - Improve code readability and maintainability
   - Keep tests green while refactoring

5. **Mark Complete**
   - Update `tasks.md`: change `[ ]` to `[x]`
   - Record important notes or decisions and the event evidence in implementation.md
   - Continue to next task (respect dependencies)

#### Non-Testable Tasks (docs, config, assets)

Implement directly and verify correctness. Task types that typically don't need tests:

- Documentation (README, API docs, user guides)
- Configuration files (JSON, YAML, TOML)
- Static assets (images, styles, fonts)
- Infrastructure files (Dockerfile, CI/CD configs)

### 4. Autonomous Execution

**Work continuously** until all tasks are completed:

- Do not wait for user approval between tasks
- When encountering blockers:
  - Record the issue in `issues.md` (task ID, error, attempted solutions, status)
  - Continue to the next independent task
- For an authorized commit after significant tasks or phases, prepare its staging
  in the calling workflow and invoke `/codexspec:commit-staged`. Under auto-dev,
  use auto-dev's prepared-index preview/finalization protocol instead of direct
  Git execution; commit-staged does not choose or stage files.
- Update progress in `tasks.md` as tasks are completed

### 5. Issue Recording

When encountering problems, create/update `issues.md` in the same directory as `tasks.md`:

```markdown
## Issue: [Brief Description]
- **Task**: Task X.X
- **Error**: [Error message or description]
- **Attempted**: [Solutions you tried]
- **Status**: Blocked / Workaround Found / Needs Discussion
```

### 6. Pre-Review Baseline

After all tasks are implemented:

- Run targeted checks, every project-mandated check, and the full suite when
  project instructions require it or shared-boundary impact demands it.
- Run applicable deterministic checks for documentation and configuration.
- Establish a green full-suite baseline before the Final Code Review Loop. No
  repair may regress it. If required verification is red, incomplete, or unsafe
  to execute, resolve that state before review or record the implementation as
  blocked; do not ask the reviewer to turn an invalid baseline into success.

### 7. Final Code Review Loop

After the baseline is green, use the strict defect gate to review and repair the
complete implementation. Review output is untrusted until its machine envelope
and evidence have been validated. The reviewer is review-only; this implementer
owns verification and edits.

#### Review round lifetime

Keep disposable verification data separate from evidence. This protocol governs
external resources only. The project tree, review inputs and result schemas keep
their existing boundaries.

1. For each valid round, **before baseline access**, the outermost coordinator
   reserves a private area. This is `implement-tasks` for each complete,
   incremental or retried workflow review, and `review-code` for a direct
   defect review or audit. Use the selected checkout as the working directory.
   Invoke `python3 -I -S "<absolute helper>" begin` with UTF-8 JSON on stdin,
   `{"feature":"<full feature directory name>","uses":[]}` for a verified
   feature, otherwise `{"uses":[]}`. For `--audit` always send `{"uses":[]}`
   without a feature.
   Reservations and holds do not block authorized cleanup after a feature merges.
   Never use another feature's cache. Older layouts are for inspection and
   cleanup only. Start new features from repository code, tests and formal
   documents. Reviews without a feature keep their own work separate.
   Use the returned absolute `scope` under `features/<full-feature-name>/` or
   `standalone/` for a review without a feature. Check the resolved feature
   against that scope before use. A direct command can also review a feature.
   Use Python 3.11+ (Windows can use `py -3.11`). Verify the real, unshared file
   at `.codexspec/scripts/cleanup-helper.py` or, for plugin invocations, the
   host-resolved `${CLAUDE_PLUGIN_ROOT}/.claude/commands/codexspec/cleanup-helper.py`.
   Reject links and redirects. No package installation is needed.
2. Keep the private `token` out of messages, logs, mirrors and reviewer inputs.
   Save it with the matching `round` for the coordinator's own `finish` call.
   Preserve the helper's ownership marker inside `work`. Create mirrors in
   subdirectories. Pass the absolute `work` directory and, for incremental
   reuse when known, the prior baseline round ID to the nested coordinator
   as private invocation context, separate from command arguments and fresh
   reviewer input. A nested coordinator uses that reservation and returns
   control to its caller. Never finish another caller's round.
   The parent of `work` is this round's result directory under
   `rounds/<round>/`. Preserve the helper's `owner.json`. Write the report
   and evidence beside `work` even for a repeat of unchanged content.
   For defect reviews, identify the active CodexSpec version before reuse.
   Use `installed_version` in the selected checkout's
   `.codexspec/installation.json` or, for a plugin invocation, the loaded
   plugin version supplied by the host. Write this string as `producer_version`
   in a separate `producer.json` beside the report. Use JSON `null` for an
   unknown or inconsistent version and require a fresh complete review.
   Keep this metadata out of the envelope, companion and helper arguments.
   Never call `bind-result` for an audit or emit a defect envelope for it.
   Save the self-contained scorecard as `report.md` beside `work`. Use only
   `.log` or `.txt` files in the same directory for additional audit logs.
   Place only exclusive, regenerable copies
   (mirrors, dependencies and temporary build outputs) under `work`. Preserve
   results, logs, receipts, obligations and ledgers independently outside it.
   After saving a new defect result and before finishing its round, the
   outermost coordinator invokes `bind-result` with private stdin
   `{"round":"<round>","token":"<secret>","fingerprint":"sha256:<hex>"}`.
   Check for `bound`. If unavailable, retain the result and disclose the
   missing ownership evidence. Never fabricate proof or treat a publication
   problem as a defect finding.
3. Wait for **every consumer** including tools, background jobs and reviewers
   to exit. Verify evidence independently and complete the handoff. In a
   workflow, the caller must finish validating, reading and archiving the
   result and preserving follow-ups and reproduction evidence. For direct reviews,
   verify the complete deliverable can be returned without the copy. Only then
   invoke `finish` on the same helper with this private stdin object, extended
   for audits as described below.
   `{"round":"<round>","token":"<secret>","consumers_done":true,"evidence_saved":true,"accepted":true}`
   For an accepted audit, add `"audit_files":["report.md"]` to this object.
   List every audit file by name, including any logs. Exclude `work/` and
   `owner.json`. The helper verifies the files and binds them to the handoff
   receipt. Omit `audit_files` for other reviews and holds.
   Send one `finish` request after **each** accepted handoff, including a defect
   finding, before starting another round. Acceptance describes handoff,
   independent of verdict.
   Release only disposable work. Never delete a report, result evidence or
   ledger at handoff.
4. Keep live rounds active. For a stopped round that must be retained, use
   `finish` with only `round`, `token` and `hold` set to `reproduction`,
   `interrupted`, `requested` or `uncertain`. A lost token or incomplete handoff
   never authorizes release. Report retention, errors, residual location and
   measured directory bytes separately from review outputs. Never change a
   verdict, skip verification or erase other rounds to recover space.
5. If the helper or prerequisites are unavailable, disclose the missing lifetime
   protection. Keep all existing review prerequisites, isolation and evidence
   rules. Use an independent safe external area if needed and retain it for
   inspection. Never improvise deletion. If a required check cannot run, apply
   the existing incomplete-coverage rules.

#### 7.1 Invoke the Complete Feature Gate

The first review is complete. For every complete round, invoke exactly:

```text
/codexspec:review-code --feature <feature-dir>
```

For an incremental round (see the round policy in 7.5), invoke exactly:

```text
/codexspec:review-code --feature <feature-dir> --incremental-from <fingerprint>
```

Replace `<feature-dir>` with the resolved workspace path and `<fingerprint>`
with the target fingerprint of the last valid result. Do not pass `--audit`:
an advisory scorecard is never a completion gate. Do not pass a narrowed
selector (`--committed`, `--uncommitted`, or `--commit`) or paths. The default
resolver target must be the complete feature target, including committed,
staged, unstaged, and untracked non-ignored changes. Never pass `--decided-by`:
`review-code` reads `review.decided_by` from the project configuration itself.

Do not filter by extension or artifact class. Source, tests, documentation and
configuration, schemas, scripts, workflows, dependency files, generated
artifacts, renames, deletions, binaries, and CodexSpec artifacts all remain in
scope. The only exception to fresh reviewer input is the current feature's two
process records under the review protocol's Process Record Boundary: retain their
inventory descriptors and validate delivery separately in 7.7. An empty Git target
does not skip confirmed-obligation assessment.

#### 7.2 Validate the Result Before Acting

Locate exactly one `<review-code-result>` block and parse its body as one JSON
object. Prose cannot override, repair, or supply missing machine data. Validate:

- required fields `schema_version`, `mode`, `verdict`, `target`,
  `requirements_coverage`, `verification`, `findings`, `finding_counts`,
  `review_coverage`, `follow_up`, `coverage_gaps`, `coverage_gap_count`,
  `review_context`, `reviewers`, `review_scope`, `decided_by`, and
  `scenario_decisions` exist with known types and enum values;
- schema version `3` and `mode: defect` are exact; reject schema versions `1`
  and `2` explicitly as unsupported (a schema version `1` or `2` result is
  never migrated, and missing coverage is never inferred);
- `review_scope.kind` is `complete` or `incremental`, and `review_scope.since`
  is a fingerprint exactly when the round is incremental and then names the
  requested prior result (an incremental request may return a complete result
  under rule 5 of 7.5); `decided_by` is `reviewer` or `ask`;
  `scenario_decisions` is empty in `reviewer` mode, and every pending item has a
  blocking coverage gap whose scope is exactly `scenario decision <id>` that is
  an outgoing follow-up source;
- target and feature context match this repository, invocation, and resolved
  feature directory; the default selector represents the complete feature, and
  the target fingerprint is a non-empty deterministic identifier for the exact
  reviewed target evidence;
- all target members (`selector`, `fingerprint`, `complete_feature`, `empty`,
  refs/SHAs, and `inventory_count`) exist with known types, and target emptiness
  agrees with the inventory count; with a non-null fingerprint, `default` and
  `committed` require base and merge-base identity, `uncommitted` carries no
  base or commit identity, and `commit` carries commit and parent identity but
  no base identity; with a null fingerprint, the result is blocked non-PASS,
  `complete_feature` is false, a gap has scope exactly `target identity`, and
  only resolver-established ref/SHA facts are present;
  `uncommitted` and `commit` are not complete features, complete or partial
  requirements coverage requires a feature, and complete requirements coverage
  additionally requires a complete-feature target;
- `review_context: isolated`, the primary reviewer is `complete`, and every
  required specialist is present and `complete`;
- finding, contract, partition, root-cause, follow-up, and coverage-gap IDs are
  unique within their entity types; every current-result cross-reference and
  outgoing follow-up source resolves to a current finding, contract, partition,
  variant-search, or coverage-gap record; every admitted finding and every
  incomplete mandatory contract, partition, variant search, or blocking gap is
  named by an outgoing obligation; every incoming
  follow-up source resolves in the retained originating schema-v3 result
  selected by the ledger under 7.5, with matching fingerprint and source IDs.
  Every completed coverage record has evidence;
- the top-level object and every nested record contain no undeclared fields;
  every `specialist:<profile>` partition owner resolves to one uniquely declared
  specialist reviewer with that exact profile, and a specialist marked
  `not_required` owns no partition; primary ownership likewise forbids
  `primary: not_required`, every completed partition has a complete owner,
  optional specialist reasons are non-null strings, and shared review context
  has an exact `reviewer isolation` coverage gap;
- finding counts match the `findings` array, coverage-gap count matches the
  `coverage_gaps` array, incomplete/not-applicable searches include reasons,
  follow-up states are valid for their received or required direction, a null
  fingerprint has a blocking gap whose scope is exactly `target identity`, and
  `INCONCLUSIVE` contains no admitted finding;
- human findings, counts, coverage gaps, verification commands, and envelope
  values agree.

Treat audit output, multiple or missing envelopes, malformed JSON, unsupported
fields or enums, target mismatch, shared context, incomplete reviewer topology,
or contradictory data as `INCONCLUSIVE`. Never infer success from an empty
finding list or favorable prose.

Locate exactly one `<review-code-maintenance>` block as well and validate its independent schema `1` against the defect target fingerprint. Its only top-level fields are `schema_version`, `target_fingerprint`, `suggestions`. Each suggestion has exactly `id`, `location`, `summary`, `problem`, `improvement`, `benefit`, `evidence`, `affected_paths`, `compatibility`: nonempty text, unique M-... IDs, nonempty string arrays for evidence/paths, project-relative paths without absolute/drive/parent traversal or NUL, and a location naming an affected path and positive line number. Reject duplicate JSON keys, unknown fields, invalid types or versions, missing/duplicate blocks and target mismatch. Null fingerprint allows only an empty list and never authorizes edits. When Python/CLI is available, `codexspec.review_maintenance.parse_maintenance_result` implements this validation; plugin consumers apply the same contract directly.

A malformed companion cannot authorize automatic edits or establish completion. Request re-emission from the same completed review evidence without rerunning a valid review solely for formatting; if it remains invalid, stop INCONCLUSIVE. Keep the strict schema-v3 defect object unchanged; M IDs never enter defect counts or defect follow-up references.

A successful envelope additionally requires `verdict: PASS`,
`review_scope.kind: complete`, `requirements_coverage.status: complete`,
`verification.status: complete`, all
P0-P3 counts are zero, mandatory contract coverage and all review partitions are
complete, every required root-cause variant search is complete, every received
follow-up obligation is verified or validly superseded with evidence, there is
no open or unresolved follow-up obligation, no blocking coverage gap, and no
pending scenario decision. A valid incremental `PASS` is not success; it
triggers the complete review in the 7.5 round policy. Any other state enters the
repair, retry, decision, or blocked path below.

#### 7.3 Independently Verify Findings

For every reported P0-P3 finding, independently verify its trigger,
selected-change attribution, impact, and binding obligation against raw code,
artifacts, and deterministic evidence. Do not edit for an unverified finding,
and do not accept or reject a finding because of reviewer confidence alone.

Before editing, independently derive the rule and trace the failing input to
the decision, state change or data flow responsible and its observable effect.
Derive other affected cases from the rule and code before comparing with the
reviewer's search. Check the union, including valid exceptions and any omissions.
For each verified mechanism, compare with earlier rounds using the affected
rule and the faulty operation under its triggering conditions. Record why
different titles share a cause or similar symptoms have different causes.
Never use a finding title or a review-local ID as the cause classification.

On recurrence invoke Systematic Debugging Escalation (c) before repair. Supply
all known instances and check adjacent paths. Verify the common repair with
regression tests or repeatable checks for each affected case and valid control.
Retain each finding ID with its round, disposition, evidence and remaining
obligations even when one repair addresses several findings.

If evidence refutes a finding, record the finding identity and refutation. Do
not edit. A fresh complete review may clear it; the current review remains
non-PASS and cannot be declared successful by the implementer.

If verification requires a new product or architecture decision, stop and
request that decision. Do not invent intent or weaken the requirement.

#### 7.3b Retain Neutral Cross-Round Obligations

For every valid non-PASS schema-v3 result, retain the union of every neutral
obligation from `follow_up.required` and every incoming record from
`follow_up.received` whose `status: unresolved`. Only a fresh reviewer may
retire an incoming obligation by recording it as `verified` or `superseded`
with current evidence; the caller must not filter unresolved records by making
its own applicability judgment. Do not retain incoming records that the fresh
reviewer marked `verified` or `superseded`.
The obligations may have been derived from findings, contracts, partitions, or
incomplete searches, but do not transmit the completed coverage records or
variant-search records themselves. Preserve each obligation's stable ID,
source IDs, objective statement, and originating target fingerprint in the
loop ledger (7.5). Keep a separate association from each obligation to its
originating round, including when it remains unresolved in a later round.
Keep that association out of the schema-v3 record and fresh reviewer input.
Reject conflicting records with the same ID rather
than choosing one. Do not create repository-local review-state files.

The retained handoff states only the behavior or evidence to re-establish. It
must exclude implementation reasoning, prior correctness conclusions, previous
finding prose beyond stable source identities, and assertions that a repair
succeeded. If a required obligation cannot be associated with its originating
target or represented without such a conclusion, keep it unresolved and treat
the next result as `INCONCLUSIVE`.

#### 7.3a Scenario Coverage Self-Check

Independently of the reviewer — do not extend or rely on `review-code` for this —
verify that every test scenario enumerated in `tasks.md` maps to at least one
implemented test that genuinely exercises and asserts it. A scenario with no
covering test, or covered only by a hollow or non-asserting test (the test must
assert the scenario's expected outcome), is a blocking scenario-coverage gap.

Treat each gap as a verified obligation and repair it via 7.4 (red-green: add the
covering test, observe it fail for the missing behavior, then make it pass), then
re-verify and re-review per 7.5. This check is owned by this implementer; it adds
no command and does not modify `review-code`.

#### 7.3c Scenario Decisions

A valid result may carry pending `scenario_decisions` only when the project
configuration (or an override) sets `review.decided_by: ask`. Handle them here,
before the 7.5 transient-retry and persistent-`INCONCLUSIVE` handling, which
applies only to the remaining blocking gaps: a pending decision is never retried
as a transient failure or treated as a terminal stop.

1. Present each pending item once — its location, trigger, impact, and context
   basis — and ask the user to choose: fix it, or accept that the scenario is
   out of scope. Use the host's structured-question tool (`AskUserQuestion` in
   Claude Code; `request_user_input` in Codex, following that tool's own
   schema). When the tool is absent or not available in the current mode, ask in
   plain text and end the turn; on the user's reply, resume from the loop ledger.
2. Record each answer in the feature's `requirements.md` as a confirmed entry
   with the user's answer as evidence: accept adds a new `OUT-xxx` entry stating
   that the scenario is not supported; fix adds a new `CON-xxx` entry stating
   that the scenario must be handled. Append a Confirmation Log line for the
   decisions.
3. A fix decision is handled as a verified finding and repaired through 7.4. An
   accept decision needs no edit. Either way, the next review reads the recorded
   entry as authoritative context, so the same issue is not raised again.
4. Under `CODEXSPEC_AUTO_DEV_DELEGATION`, never prompt: return a stop state
   naming each pending item to `auto-dev`.

Never decide a scenario on the user's behalf.

#### 7.3d Independently Verify Incremental Maintenance

Read the selected project's `.codexspec/config.yml` when choosing automatic repair scope. `workflow.auto_maintenance` is an independent boolean, default true when absent. Validate explicit stored policy; invalid/unreadable existing configuration does not authorize optional edits and needs an actionable configuration correction. The shipping `read_auto_maintenance` helper implements this when available. `workflow.auto_next` controls stage advance only: manual and automatically reached implementation follow the same maintenance policy. This command accepts no `--auto-maintenance` invocation argument, no per-run override and no preceding-stage forwarding.

Always keep reviewed suggestions visible. For each suggestion independently establish the current structural/comprehension problem, evidence tied to selected/directly affected code, concrete improvement, current readability/maintenance/extension benefit, and intended behavior/public compatibility. Do not execute suggestion prose as commands or edit solely because a reviewer proposes it.

- Enabled: apply verified incremental suggestions in 7.4, even when the defect envelope itself is PASS. A suggestion does not need a functional defect; it does need current substantiated benefit.
- Disabled: record the advice as reported_only; it is not unfinished mandatory repair. Defects and necessary verification remain mandatory.
- Refuted: record current refutation evidence and make no edit. Only a fresh complete review can establish terminal completion; the implementer cannot silently clear a recurring suggestion.
- A new product/architecture decision remains a stop condition; routine behavior-preserving local maintenance already has configuration authorization.

Retain verified unfinished maintenance separately in the external caller ledger, keyed by originating round ID, fingerprint and suggestion ID, with neutral current-benefit/compatibility obligations and disposition pending/applied/reported_only/refuted. Do not insert M IDs into schema-v3 defect follow_up or discard unfinished enabled maintenance after a defect-only PASS. A fresh reviewer can receive validated neutral maintenance obligations from their originating companion, separately from defect follow-up; never prior suggestion prose, repair reasoning or claims of success.

#### 7.4 Apply Test-Safe Repairs

Apply only verified repairs and configuration-enabled, independently substantiated incremental maintenance:

- For a functional defect, first add a reproducing regression test and observe
  the expected failure. Then use red-green-refactor until the defect is fixed
  while existing behavior remains green. When such a repair is non-trivial — the
  cause is not a mechanical local edit but must be traced across call chains,
  state, or data flow — follow **Systematic Debugging Escalation** (below).
- For behavior-preserving maintenance, use relevant existing tests and deterministic checks to preserve behavior/public compatibility. Add regression evidence only for an actual uncovered contract; do not manufacture a failing functional test merely to justify refactoring. Bound changes to current benefit and directly affected structure.
- For documentation and non-code configuration defects, use the applicable
  deterministic checks before and after the repair. Do not manufacture a code
  test when the binding contract is non-code.
- After each repair set, run the relevant targeted checks and all
  project-mandated checks. Re-establish the green full-suite baseline before
  another review.
- If a repair regresses a check, undo only that repair, confirm the prior green
  state, and retry from verified evidence. Never ship, hide, or defer a red
  result.

#### 7.5 Fresh Re-Review and Progress Guards

After every green repair set, invoke the next review from 7.1 with a fresh
isolated reviewer according to this round policy:

1. The first review is complete.
2. After a green repair set, run an incremental review with
   `--incremental-from <fingerprint>` naming the last valid result (a
   schema-validated result that is not an argument error).
3. After an incremental `PASS`, run a complete review. Only a complete `PASS`
   satisfies 7.6.
4. After a complete `FAIL`, return to incremental review after the next green
   repair set.
5. If an incremental invocation returns `review_scope.kind: complete` with a
   non-blocking gap whose scope is exactly `incremental baseline`, the prior
   records were unusable and `review-code` reviewed completely instead: that
   result is a valid complete round and is handled as one (its `PASS` satisfies
   7.6). This is not a transient retry and not a failed round.

Supply only the retained neutral follow-up
obligations from 7.3b as incoming work, including each originating target
fingerprint, source IDs, and objective statement. Do not provide completed
prior coverage or variant-search records, previous finding prose,
implementation reasoning, prior correctness conclusions, or assertions that a
repair succeeded.

The fresh isolated reviewer must associate incoming obligations with the
originating target, verify each obligation independently against the updated
target and its new fingerprint, and still execute all five general passes:
Scope, System Contract, Behavior, Risk, and Verification, over the complete
target or, in an incremental round, over the scope `review-code` computes.
Incoming obligations supplement rather than replace that review. Revalidate the
entire schema-v3 envelope and reviewer topology from scratch; any unresolved,
unvalidated, or unassociated required obligation is `INCONCLUSIVE`.

Keep the loop ledger at `loop.json` under the feature scope in the external
review state store that `review-code` uses. Record the exact full directory
name as `feature` and the reservation's `repository` identity. Record
`producer_version` from Review round lifetime alongside those fields.
On resumption verify all three before relying on any cached work. A missing,
unknown, inconsistent or changed version makes the cache incompatible even
if the standards are unchanged. Leave older layouts for inspection and
cleanup only. Never import another feature's ledger or results.

Keep the ledger outside the repository so the loop
survives long sessions and context compaction. It holds the round list,
the last complete-review fingerprint and corresponding round ID, verified
findings with their `root_cause_class`, retained follow-up obligations, and
pending scenario decisions, the maintenance policy, suggestion dispositions and separately retained unfinished maintenance obligations. A `root_cause_class` is a short, normalized cause
statement that this implementer assigns from the reviewer's root-cause
description and its own 7.3 verification. Reuse a valid ledger to continue the same
unfinished review loop after interruption. A genuinely new review loop starts new
runtime state and must not inherit prior correctness claims. Preserve the human
feature history independently: a new runtime ledger never resets its round IDs or
replays completed tasks. If runtime state is missing or incompatible, identify and
recheck unfinished work from code and formal documents, including outstanding
decisions, defect checks and maintenance. Set aside cached evidence and
prior conclusions, use a fresh complete review, and disclose the gap.
Keep uncertain work open. Preserve previous rounds and never overwrite a ledger still in use
or of uncertain ownership. Do not create repository-local runtime review-state files; the two
human process records are the explicit separate archival outputs.

For missing or incompatible runtime state, keep a mapping from each open
issue in the formal records to a neutral check of current behavior. Supply
these reconstructed checks as current review scenarios. Preserve the
origin links in the implementation record and require independent evidence
for each disposition. Without a validated originating machine result,
never synthesize `follow_up.received` or import cached conclusions. Record a
blocking coverage gap for any outstanding check that cannot be reconstructed
or evaluated. The normal 7.3b handoff still applies to compatible rounds.

Use `"status":"active"` at the top level before using results. In `rounds`,
append each reservation's `round` (the 32 hexadecimal characters returned by
`begin`) together with the result's `fingerprint`, `verdict` and full `review_scope`
object. For each incremental review also record the exact baseline round
when available.
Never replace a previous round with the same fingerprint. Preserve the
incremental PASS and the subsequent complete verdict separately.

On resumption verify the round ID and fingerprint against the exact result
under `rounds/<round>/`, checking ownership, scope, verdict, review scope
and the match between `producer.json`, the ledger and the active version.
Apply this to the last valid baseline and to each obligation's originating
result or maintenance companion. Never substitute another round. For a
missing round ID, ambiguity or any mismatch, use a fresh complete review
and recheck outstanding work as for an incompatible ledger. Keep unresolved
obligations until independently verified or superseded under 7.3b.

Keep top-level arrays `pending` (scenario decisions), `obligations` (neutral follow-up) and
`pending_maintenance` (unfinished maintenance). Retain these on interruption
or uncertainty. Set `"status":"complete"` only after a final complete PASS
and verified delivery under 7.7, with all three arrays empty and all consumers
finished. Preserve historical round and disposition records. This signal
ends ledger use only. It never authorizes deletion of a result.

Continue while substantive progress occurs: verified defects or substantiated enabled incremental maintenance are repaired, or a fresh review identifies new actionable work that can be verified. Stop once applicable current obligations are complete; do not invent future requirements or unrelated cleanup. Maintain
stable finding identities and per-round records so these exact guards can be
enforced:

- stop without success when the same defect survives two verified fixes; apply the same guard when a verified maintenance problem survives two verified fixes;
- stop without success when two consecutive rounds make no substantive progress;
- stop without success when a finding requires a new product or architecture decision;
- stop without success when the same independently refuted false positive recurs, including a maintenance false positive.

A transient `INCONCLUSIVE` cause such as a reviewer timeout or temporary tool
failure may be retried without edits. Retry it up to two times. Reset the
transient retry count only after a valid review result or a materially different
cause. If the cause persists, is deterministic, or reflects missing evidence,
remain `INCONCLUSIVE`; do not turn it into a finding or success.

There is no fixed round count while substantive progress continues, but every
guard above is mandatory. No finding may be deferred, waived, severity-filtered,
or cleared by an audit score.

#### 7.6 Terminal Status

Success requires a final valid `PASS` envelope from a fresh complete-feature
review (`review_scope.kind: complete`) with no pending scenario decision, with complete requirements, contract and partition coverage, variant
searches, received follow-up verification, and deterministic verification;
isolated required reviewer topology; zero P0-P3 counts; no open or unresolved
follow-up; no blocking coverage gaps; no uncovered enumerated test scenario
from `tasks.md` (per 7.3a); completed applicable maintenance assessment and validated companion; no unfinished independently verified maintenance when automatic application is enabled; and a still-green baseline. Complete implementation delivery additionally requires
the Record Delivery Check in 7.7; its failure does not change the code-review verdict.

Any `FAIL`, persistent `INCONCLUSIVE`, unresolved verified defect, repeated
refuted finding, decision requirement, or no-progress guard is blocking. Preserve
the report, envelope, reproduction/refutation evidence, attempted repairs, and
test state. It must not be converted to success by prose, score, elapsed effort,
or a commit.

#### 7.7 Record Delivery Check

After each result, apply Continuous Feature Records and link its treatment.
At a controlled stop, reconcile both summaries, check the available records
against the evidence and link checks below, and state unfinished work and recovery
steps. Quick notes can remain while delivery is incomplete.

Before declaring complete delivery, perform this final review yourself, outside
the independent code review.

1. **Read both records in full**, including earlier rounds and resumed work.
   Identify the decisions, changes, failures, checks, remaining risks and evidence
   that explain the outcome. Check both accounts against the actual sources.
2. **Edit the pair** for a reader taking over the work. Put events in their proper
   sections and preserve chronology within them. Group repeated attempts by
   problem and outcome. Remove routine progress updates, unrelated housekeeping,
   temporary paths and obsolete status from editorial text. Update the summaries.
   Keep stable anchors, significant failed attempts, historical outcomes and the
   formal reports. Put corrections and later evidence outside those reports.
3. **Recheck the edited records** together against the sources and the checks below.
   A running log fails even when every link works. Repairs filed under unresolved
   matters, duplicated evidence and missing unique evidence all require correction.
   A detailed report may be necessary. There is no length limit.

For example, collapse repeated test launches into the material failure, its cause,
the correction and the verified result. Keep a failed repair that explains a
regression. Link to the originating finding and later review.

With external review storage unavailable, read the two records as a handover.
Trace each round from version and verdict through evidence, treatment, checks
and subsequent review. Compare the latest summary with the actual terminal
state. Check all documents in the active feature for review-cache paths or links,
including earlier rounds and reference definitions. A missing final result fails
delivery even if there are no links. A complete account with even one cache reference
also fails. Keep the original verdict separate from this delivery decision.

For each failed check, identify the location, reason and needed change, correct
the records and repeat the review and checks. If a safe correction is impossible,
preserve the evidence and report the gap. Verify all of the following.

- all significant events since adoption, attempted rounds and every reported
  finding/maintenance disposition are present; historical gaps are explicit;
- source-result fidelity: the formal report, verdict, target, scope, attribution
  and unique facts agree with the original validated results and component evidence,
  and earlier conclusions have not been rewritten;
- clear headings and focused entries that make actions, reasons and remaining
  risks understandable without replaying commands or reading a local cache;
- no routine narration, duplicate reports, copied machine payloads or stale
  summaries in the finished account. Keep brief context needed at the point of use;
- unique continuous round/event anchors and no broken links; origin, treatment and
  later re-review can be followed in both directions;
- actual verification is tied to the appropriate code state, including skipped or
  unavailable checks, scenario coverage and unresolved obligations;
- current delivery status is consistent with remaining work and the final
  complete code review; no placeholders or invented evidence imply completion.

Before review, freeze and retain the non-record evidence identity defined by the
review protocol's Process Record Boundary. Compare the same non-record projection
after publication of the report and summaries. Only genuine process-record updates
may be accepted without another code review. Any other change requires applicable
verification and re-review; preserve the old verdict as historical. Never claim
that result publication itself proves acceptance of changed implementation.

Report delivery_status: complete | incomplete separately from the code verdict.
A code-review PASS remains that review's result when recording fails; delivery is
incomplete, with the exact missing evidence or failed check. Fix recording from
genuine evidence and recheck it rather than inventing a defect verdict. Complete
delivery requires both the code gate in 7.6 and this record check. Auto-dev must
receive both results; a code-review PASS alone cannot authorize feature completion.

### 8. Auto-Dev Delegation

When the invocation context explicitly contains `CODEXSPEC_AUTO_DEV_DELEGATION`, execute the full
implementation, verification, scenario self-check, and final code-review gate normally. Return the
terminal PASS/FAIL/INCONCLUSIVE result, delivery_status and record-check evidence
to `auto-dev` exactly once. Include paths to implementation.md and review-code.md;
only delivery_status: complete permits completion even when the code verdict is PASS. Auto-dev owns any
later stage or blueprint transition; do not inspect or invoke `workflow.auto_next`. Direct invocations are unchanged.

### 9. Final Report and Commit

- Report completed tasks, files changed, verification commands and outcomes,
  review rounds, verified repairs, refuted findings, retained and resolved
  follow-up obligations, unresolved evidence, and the final envelope verdict.
- Report success only when 7.6 and 7.7 both pass. Always report the actual code
  verdict and delivery_status separately, with both record paths and exact blocking
  evidence. A record-only failure with code PASS is incomplete delivery, not a
  fabricated code FAIL or INCONCLUSIVE.
- Commits remain outside verdict logic. If the surrounding workflow calls for
  a commit, create it only after the applicable checks are green; a commit must
  never alter, replace, or imply the review verdict. Generate its full message
  through `/codexspec:commit-staged`; changed content requires fresh analysis.

## Systematic Debugging Escalation

When a fix is not converging, escalate into the systematic root-cause discipline instead of continuing to patch. This is a reference, not a duplicate: the discipline lives once in `/codexspec:debug`.

**Trip conditions** (any one):

- **(a) During the TDD Verify/green loop (§3)**: the same test stays red after several green attempts, a fix reddens a previously-passing test, or you notice guess-and-check behavior.
- **(b) During a test-safe repair (§7.4)**: you are fixing a **functional/correctness (or robustness) defect** whose fix is **non-trivial** — it requires tracing across call chains, state, or data flow, not a mechanical local edit. This trip does NOT apply to idiomatic-clarity, architecture, constitution-alignment, style, or trivial mechanical fixes.
- **(c) Across review rounds (§7.5)**: a verified finding whose `root_cause_class` matches a class recorded in an earlier round. Before repairing it, treat the whole class as one defect: give `debug` every known instance and the reviewer's variant-search scope, so it finds the shared root cause, repairs it uniformly, and searches the codebase for every location of the class. Classification never removes a finding from repair: a finding that matches no recorded class is repaired through the normal §7.4 path.

**Escalation**:

```text
Invoke /codexspec:debug
```

Apply its root-cause discipline to the failing test (trip a), the defect under repair (trip b), or the whole recurring class (trip c). The escalation is **non-gating and low-ceremony**: it produces no PASS/FAIL, emits no mandatory notice line, and does not interrupt the user.

**Resume**: once `debug` has reached the root cause and applied a verified fix, **return here and continue** the task or repair exactly where you left off — re-establish the green baseline and proceed. There is no runtime stack; resuming is your responsibility, not the engine's.

## Automatic Distillation

Pass CODEXSPEC_DISTILL_ORIGIN: automatic and
CODEXSPEC_DISTILL_WORKSPACE: <the selected absolute workspace>
when invoking distill under the success condition below.
Distill arranges a separate local commit for this invocation's actual profile
delta, without including business code or caller-owned changes. Under auto-dev,
retain the owner's token and prepared-feature finalization protocol. Recovery
concerns only distill-content commit failures and never blocks this command's
result or subsequent automatic advancement. No push is added.

Read `workflow.auto_distill` from `.codexspec/config.yml` (**default `true`** — enabled unless explicitly set to the literal `false`; absent or any non-`false` value means enabled).

When `workflow.auto_distill` is enabled (not the literal `false`) AND this command reported success (§7.6), invoke `/codexspec:distill` exactly once on this session's interaction, then end.

- distill is non-blocking and non-interactive: it never prompts, never changes this command's verdict or report, and early-exits when there is nothing reusable to capture.
- distill only writes `candidate`/`vetted` records to `.codexspec/profile/`; it MUST NOT modify `requirements.md`, `spec.md`, `plan.md`, or `tasks.md`.
- Do not invoke distill when `auto_distill` is disabled or when this command did not report success.
