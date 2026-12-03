# Feature Specification: Tool Runtime Reliability

**Feature**: `2026-1130-1529r2-tool-runtime-reliability`
**Authority**: [Confirmed requirements](requirements.md), final confirmation 2026-12-02
**Status**: Ready for design

## Context and Goals

Repair the seven verified defects in feature creation, delivered permissions,
review inventories, commit snapshots, description inputs, checklist prerequisites,
and onboard routing through the official upstream distribution. Preserve public
contracts and user-owned state; implementation mechanisms remain design choices.

## Terms

A full feature name combines generated ID and short name; it names the feature
directory and branch. New-feature creation allocates these; continuing a feature
may edit its documents. A gitlink records a child repository's commit and differs
from uncommitted edits inside that child. The selected index is the caller's
ordinary or explicitly supplied alternate staging area. A history-only merge
has the same complete Git tree as current HEAD, including file modes/gitlinks.
The review target is exactly the caller-selected Git scope.

## Functional Requirements

### REQ-001: Stop new-feature creation when its directory or branch already exists

**Sources:** NEED-001, CON-001, CON-002

A request to create a new feature must not reuse or overwrite a
  directory or Git branch that already has the generated full feature name.
  If required branch creation fails, the script must stop rather than continue
  creating the new feature's documents or report successful creation.

**Acceptance criteria:**

1. For a new-feature request, if either
   `.codexspec/specs/<full-feature-name>/` or its corresponding Git branch
   already exists, stop with an error before writing into that directory or
   switching to that existing branch. This applies even when the directory is
   empty or only the branch exists.
2. Leave the existing directory, its files, and the existing branch unchanged.
   In particular, do not replace its `requirements.md` with the initial
   document for the new request.
3. If two creation attempts generate the same full feature name, they must not
   both acquire and write into the same new directory. An attempt that did not
   acquire the destination must report the conflict.
4. When the selected creation mode requires a Git branch, branch creation must
   succeed before writing the initial `requirements.md`. If branch creation
   fails, return a nonzero exit status and explain the failed step. If another
   required creation step fails, stop subsequent writes and do not report success.
5. Do not follow symbolic links or equivalent supported-platform directory
   redirects in the feature-storage path to write into another location.
   Failure cleanup may remove only disposable items created by that attempt;
   it must not delete pre-existing directories, caller-owned content, or link
   targets.
6. This rule applies to allocating a new feature. Selecting an existing feature
   for continued work may still modify its documents through the normal workflow.
   Explicitly resuming an interrupted managed creation must retain its assigned
   directory/branch, using the existing recovery checks.
7. Preserve normal successful creation and existing worktree on/off policies.
   A repeated short name with a different generated ID is not a conflict.

#### Scenario: Existing full name

- **WHEN** a new-feature request encounters its generated directory or branch already present.
- **THEN** creation rejects the conflict before replacing documents or adopting the branch; explicit continued work remains allowed.

### REQ-002: Install directly invoked scripts with usable execution permissions

**Sources:** NEED-002, CON-001, CON-002

After a fresh CodexSpec initialization or an installation update,
  a script that an installed skill instructs the user or agent to execute directly
  must run with that documented invocation, without a manual permission repair.

**Acceptance criteria:**

1. On supported POSIX systems, install actual directly invoked Bash scripts
   with execution permission. Cover at least the three scripts named above.
   Calling their documented paths must not require users to run `chmod` or
   discover an undocumented `bash <script>` workaround.
2. Correct the shipped script permissions and the installation process wherever
   each causes this failure. A correct executable bit in the source checkout
   is insufficient if `codexspec init` loses it when writing the installed copy.
3. Updating a previously initialized project must repair its affected managed
   script copies even if those copies already exist without execution permission.
   Keep the existing installation rules that preserve project-authored content.
4. Permission handling must preserve the script bytes provided by the upstream
   source. Files that are only loaded by another script, rather than executed
   directly, need not become executable for this repair.
5. Verify both installation from a repository checkout and installation from the
   supported packaged distribution artifacts. Keep the existing PowerShell
   invocation rules; Windows scripts are not subject to POSIX executable bits.

#### Scenario: Installed direct invocation

- **WHEN** a fresh or updated supported installation writes a directly invoked script.
- **THEN** the documented invocation works without manual permission repair.

### REQ-003: Build the requested review inventory without hiding or misreading changes

**Sources:** NEED-003, CON-001, CON-002

The review resolver must accurately identify the files and
  submodules in the requested Git target. If a Git read needed to establish that
  inventory, its completeness, or a selected file's type fails, the resolver
  must report that failure instead of returning a successful inventory.

**Acceptance criteria:**

1. Check the result of Git operations used to collect changed paths, determine
   whether excluded uncommitted changes exist, or read the selected objects'
   metadata/content. On failure, return a nonzero exit status and a machine-readable
   JSON error identifying the failed operation. An empty successful list must mean
   that the requested target really has no changes, not that its read failed.
   Preserve existing permitted fallback steps when an optional base-discovery
   method is unavailable; do not use a failed required read as an empty result.
2. Include submodule changes that belong to the requested target even when
   `diff.ignoreSubmodules`, a local `submodule.<name>.ignore` setting, or an
   ignore setting in `.gitmodules` normally hides them from Git display output.
   Cover staged and unstaged inventories, the default complete-feature target,
   committed-only targets, and selected commits, including applicable root and
   merge commit cases.
3. Preserve each path and rename's old path exactly when encoding the inventory
   as JSON. Spaces, Unicode, newlines, and non-NUL control characters supported
   by Git and representable in JSON must neither corrupt that JSON nor split
   one filename into several entries. Preserve supported requested argument
   values through the same encoding.
4. Distinguish local branches, remote-tracking branches, and tags by their Git
   reference identity. Names containing slashes, such as `release/feature`,
   must not be reduced to their last component; slash-containing remote names
   must also resolve correctly.
5. When a branch is requested or used as the default base, a same-named tag must
   not replace it. If the caller explicitly supplies a full Git ref, use that
   exact ref. Determine whether the current branch is the base branch using
   the resolved branch identity, so committed feature changes are not omitted.
6. For committed-only or selected-commit review, determine regular-file,
   binary-file, symlink, or submodule classification from the selected Git
   objects, not a later index or working-directory version. For targets that
   include current changes, use the corresponding current material. Handle
   deletions and replacements between file types according to that target.
7. Reject empty values for options that require values and invalid parent
   selections, including an excessively large parent number. Return structured
   argument errors rather than silently applying defaults, producing malformed
   JSON, or failing in shell arithmetic.
8. Keep existing target-selection and completeness rules: a chosen target must
   not silently become another target; root commits compare against the empty
   tree; merge commits use the existing disclosed first-parent default or valid
   explicitly selected parent. Inventory collection remains read-only against
   repository files, index, refs, and configuration.

#### Scenario: Required Git read failure

- **WHEN** a required inventory, completeness or object read fails.
- **THEN** the resolver exits nonzero with structured error rather than successful empty or partial inventory.

### REQ-004: Determine staged content and merge-message requirements from the selected index

**Sources:** NEED-004, CON-001, CON-002

Commit helpers must recognize changes in the caller-selected
  staging area, including recorded submodule versions. They must require a
  generated description for a merge whose proposed Git tree differs from current
  HEAD, and must reject a failed Git read before returning an analysis snapshot.

**Acceptance criteria:**

1. Adding a recorded submodule, changing its recorded commit, or removing it in
   the selected index must count as staged content under each of the three
   ignore-policy locations listed in NEED-003. Ordinary-file and submodule-only
   staging must both work.
2. Compare the complete proposed Git tree with the tree of current HEAD when
   deciding how to describe a merge. A difference only in a recorded submodule
   version still makes the merge contain changes: generate its message through
   `commit-staged` using the integrated changes relative to current HEAD.
3. Only when those trees are equal may a pending merge retain Git's default
   merge message and use `message: null` in finalization. Keep tree and merge-parent
   verification for that case. Non-merge staging with no changes must still be
   rejected; an ordinary changed file and a valid history-only merge must still
   complete successfully.
4. A Git result meaning “no difference,” a result meaning “differences exist,”
   and a failed Git command are three distinct outcomes. On a failed read,
   return an error, do not issue a valid analysis snapshot, and do not proceed
   to commit based on that failed check.
5. Apply this behavior to the shared upstream commit runtime and every installed
   standalone copy, including the Claude plugin helper. Prepared-commit checks
   that verify which paths a proposed tree changes must also include gitlinks.
6. Use the caller's ordinary index or its explicitly supplied alternate index
   throughout analysis and finalization. Do not switch to another index or add,
   remove, or commit unrelated staged changes. Keep existing checks for analyzed
   tree/HEAD equality, merge parents, operation ownership, concurrent changes,
   native Git hooks, and interrupted-operation recovery.

#### Scenario: Staged submodule-only merge

- **WHEN** the proposed merge tree differs from HEAD only in a gitlink.
- **THEN** the snapshot requires semantic analysis and finalizes with the analyzed message rather than the default-message exception.

### REQ-005: Supply complete diffs to commit, PR, and release-note descriptions

**Sources:** NEED-005, CON-001, CON-002

`commit-staged`, `pr`, and `release-notes` instructions must
  provide their description generator with the file list and full differences
  for their selected changes, including recorded submodule changes hidden by Git
  display settings.

**Acceptance criteria:**

1. Include the addition, recorded-version change, or removal of a submodule in
   every applicable file list and full diff used to write the description.
   This must work when ordinary-file changes and submodule changes occur together,
   so the ordinary files do not conceal a missing submodule entry.
2. `commit-staged` continues to describe only changes in the selected staging
   index relative to current HEAD. Do not include unstaged edits, including
   edits inside a submodule's working directory, as though they were staged.
3. `pr` continues to describe the selected branch changes from its merge base
   with the target branch through HEAD, using the existing three-dot comparison.
   `release-notes` continues to use the caller's resolved from/to release range.
   Including submodules must not change either comparison's endpoints.
4. Correct both the Codex and Claude command instructions through their upstream
   authoring sources. Fixing the helper snapshot alone does not satisfy this
   requirement if the subsequent diff commands still omit submodules.
5. Collect complete diffs without editing user Git configuration, staging
   additional files, or adding changes outside the selected index/range.
   Record the parent repository's submodule version changes; this does not require
   treating every file inside a child repository as a changed parent-repository
   file.

#### Scenario: Mixed description input

- **WHEN** ordinary-file and recorded submodule changes coexist under ignore policies.
- **THEN** all prescribed applicable file lists and full diffs include both inside the original index/range.

### REQ-006: Generate a requirements-quality checklist when plan and tasks are absent

**Sources:** NEED-006, CON-001, CON-002

For a selected feature with `spec.md`, the `checklist` skill
  must be able to check requirement quality even if that same feature has no
  `plan.md` or `tasks.md`.

**Acceptance criteria:**

1. Resolve the requested feature directory and verify that the directory and
   its `spec.md` exist. Missing optional plan/tasks must not block checklist
   generation. Missing the required specification is still an error.
2. If that directory contains `plan.md` or `tasks.md`, use each existing file
   as additional context. Do not require the missing optional file to be created.
3. Determine document availability both when the path resolver returns an
   available-document list and when it returns only paths. In the latter case,
   inspect actual files in the same selected directory.
4. Do not select a different feature directory or borrow its plan/tasks to make
   the prerequisite check succeed.
5. Correct both Codex/Claude instructions and corresponding Bash/PowerShell
   invocations. Limit the relaxed plan/tasks prerequisite to callers where
   those documents are optional; workflows that already require plan or tasks
   must still reject their absence.

#### Scenario: Optional plan/tasks

- **WHEN** a selected feature has spec.md but lacks plan.md and tasks.md.
- **THEN** checklist generation can proceed, while missing required spec still fails.

### REQ-007: State and enforce onboard's Git prerequisite for each isolation setting

**Sources:** NEED-007, CON-001, CON-002

`onboard` must explain when Git is required by workspace
  isolation. Its instructions must not promise that every initialized plain
  directory can run onboard regardless of its isolation configuration.

**Acceptance criteria:**

1. Require an initialized CodexSpec project in every case. If `.codexspec/` is
   absent, stop and explain that `codexspec init` is required.
2. When `.codexspec/config.yml` explicitly contains the boolean
   `workflow.worktrees: false`, onboard may run without a Git repository.
   Its profile-record writes occur in that selected project's
   `.codexspec/profile/` directory.
3. When isolation is enabled or the setting is absent, require a Git repository
   and successful selection/preparation of the allowed worktree before creating
   profile directories or writing records. Those writes occur only in that
   ready worktree's `.codexspec/profile/`, not in the invoking checkout merely
   because routing failed.
4. If a required Git repository or ready workspace is unavailable, stop and
   explain the unmet prerequisite and available user-controlled correction.
   Do not initialize Git, modify the isolation setting, or fall back to in-place
   writes automatically.
5. Document the allowed Git operation precisely: workspace routing may create
   or prepare the branch/worktree required by the existing routing workflow.
   This permission does not authorize onboard's scan to edit source, tests, or
   the constitution, or to stage/commit its extracted profile records.
6. Create a missing profile scaffold only after the applicable prerequisite and
   workspace checks succeed. Preserve existing records under onboard's existing
   no-clobber rules, retain its scan behavior and standalone/manual invocation
   policy, and keep the two host instructions consistent.

#### Scenario: No Git repository

- **WHEN** onboard runs in an initialized non-Git directory.
- **THEN** explicit worktrees:false permits in-place profile writes; default/enabled isolation rejects before profile creation.

## Non-functional Requirements

### NFR-001: Deliver upstream fixes to every affected installed entry

**Sources:** CON-001

Implement the seven repairs in the CodexSpec authoring sources
  and installer so affected Codex/Claude commands, Bash/PowerShell scripts, and
  commit helpers receive the correction through normal distribution/installation.
  Preserve existing worktree isolation and caller-index protections.

**Acceptance criteria:**

1. Change the repository's actual authoring sources for distributed commands and
   shared runtime, then regenerate the templates and installed copies according
   to repository rules. A manual fix made only in an installed skill, command,
   or helper is not the upstream deliverable.
2. Follow each verified defect through the directly affected callers, helpers,
   corresponding platform implementations, and description-generating commands.
   Check related occurrences without expanding into an unrelated repository audit.
3. Add deterministic regression checks for each repaired failure and relevant
   success/failure controls. Cover fresh installation, updating an installation,
   and the supported platform behavior affected by the change.
4. Validate generated-file and packaged-distribution consistency before delivery.
   Report actual execution coverage: static PowerShell inspection or a macOS run
   is not evidence that Windows/PowerShell execution passed.

### NFR-002: Preserve command contracts and user-owned state while repairing defects

**Sources:** CON-002

Keep existing public command names, supported review selectors,
  diff ranges, configuration defaults, and supported runtimes except where an
  approved correction explicitly changes the faulty behavior. Read all selected
  changes without rewriting user Git ignore settings. Do not stage unrelated
  files, bypass hooks/checks, or fall back to another checkout after an isolation
  failure. Protect documents in an already allocated feature directory from
  replacement by a new-feature creation attempt; authorized edits while
  continuing that feature remain allowed.

## Expected Failure Behavior

A required creation failure stops later writes and cannot report success. A failed
required review read or invalid argument returns structured errors; optional
Git base-discovery fallback remains allowed under the existing rules. Failed
commit reads cannot authorize snapshots; empty non-merge staging is rejected.
Missing optional checklist plan/tasks does not fail; missing spec does. Onboard
checks initialization and setting-dependent Git/workspace prerequisites before
profile creation and never changes isolation configuration implicitly.

## Out of Scope

**Sources:** OUT-001

This work does not change the reporting projects' application
  code, Docker images, deployments, or production data; bulk-update their
  CodexSpec installations; add public commands; migrate worktree directories;
  or redesign review policy. Publication, remote pushes, and PR merging remain
  subject to their applicable workflow and authorization.

## Assumptions and Open Questions

No new product assumptions. OPEN-001 is resolved by final user confirmation;
no unresolved question blocks design. No particular implementation mechanism is
required beyond the behavior and compatibility constraints above.

## Requirements Traceability

| Confirmed entry | Specification coverage |
|---|---|
| NEED-001 | REQ-001, including every numbered acceptance criterion |
| NEED-002 | REQ-002, including every numbered acceptance criterion |
| NEED-003 | REQ-003, including every numbered acceptance criterion |
| NEED-004 | REQ-004, including every numbered acceptance criterion |
| NEED-005 | REQ-005, including every numbered acceptance criterion |
| NEED-006 | REQ-006, including every numbered acceptance criterion |
| NEED-007 | REQ-007, including every numbered acceptance criterion |
| CON-001 | NFR-001 and delivery coverage of REQ-001–007 |
| CON-002 | NFR-002 and expected failure behavior |
| OUT-001 | Out of Scope |
