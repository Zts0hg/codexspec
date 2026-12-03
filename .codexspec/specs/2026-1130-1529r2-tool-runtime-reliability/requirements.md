# Requirements: Tool Runtime Reliability

**Feature ID**: `2026-1130-1529r2`
**Status**: Confirmed
**Last Scope Confirmation**: 2026-11-30
**Final Checklist Confirmation**: 2026-12-02
**Investigation Baseline**: `b12e077555923fe2d6748ea511c48554b1937e91`

## Authority Rules

- NEED-001 through NEED-007, their acceptance checklists, CON-001, CON-002,
  and OUT-001 are confirmed downstream requirements.
- OPEN-001 is resolved. No unresolved question blocks specification generation.
- Existing confirmed requirements cited below remain binding in their applicable
  scope. Technical mechanisms remain design choices unless the user confirms a
  specific mechanism.
- Replaced confirmed entries retain their history with `Status: superseded` and a
  link to their replacement.

## Goal and Terms

Repair seven defects in the CodexSpec scripts, command instructions, commit
runtime, and installation process. The corrected upstream distribution must
deliver the same required behavior to the affected supported installations.

The following terms identify the objects to which the requirements apply:

- **New-feature creation** allocates a new feature directory and, when required
  by the selected mode, a new Git branch. **Continuing an existing feature**
  selects its already allocated directory/workspace and may edit its documents
  through the normal requirements workflow.
- A **full feature name** contains both the generated feature ID and short name,
  for example `2026-1130-1529r2-tool-runtime-reliability`. It is the basename
  under `.codexspec/specs/` and the corresponding feature branch name. Two
  features may have the same short name when their generated IDs differ.
- The **selected review target** is the set of changes requested by a review
  invocation: for example, uncommitted changes, the committed branch difference,
  or a particular commit. Including submodules does not expand that target.
- The **selected index** is the Git staging area supplied by the caller: either
  its ordinary index or an explicitly supplied alternate index.
- A **recorded submodule version** is the child-repository commit recorded by the
  parent repository in an entry called a gitlink, with Git mode `160000`.
  This version is distinct from edits inside the child's working directory.
- A **Git tree** records tracked file paths, contents, file types/executable modes,
  and recorded submodule versions. A merge is **history-only** when its proposed
  tree equals the tree of the current HEAD commit; otherwise the merge includes
  changes that need a generated commit description.

The user confirmed the seven repair categories and cross-surface constraint with:
“确认以上范围作为上游修复需求，编写需求清单来给我确认”.
The complete checklist and boundaries were subsequently confirmed on 2026-12-02
with: “确认之前列出的需求清单”.

## Needs

### NEED-001: Stop new-feature creation when its directory or branch already exists

- **Status**: confirmed
- **Statement**: A request to create a new feature must not reuse or overwrite a
  directory or Git branch that already has the generated full feature name.
  If required branch creation fails, the script must stop rather than continue
  creating the new feature's documents or report successful creation.
- **Verified Trigger**: With `workflow.worktrees: false`, the Bash script
  writes `requirements.md` before attempting branch creation. An existing
  destination's requirements are overwritten, and branch creation failure is
  followed by a successful exit.

**Acceptance checklist — Status: confirmed**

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

### NEED-002: Install directly invoked scripts with usable execution permissions

- **Status**: confirmed
- **Statement**: After a fresh CodexSpec initialization or an installation update,
  a script that an installed skill instructs the user or agent to execute directly
  must run with that documented invocation, without a manual permission repair.
- **Verified Trigger**: Fresh initialization on macOS creates `0644` copies of
  `create-new-feature.sh`, `check-prerequisites.sh`, and `review-context.sh`.
  Executing those paths directly fails with `Permission denied`.

**Acceptance checklist — Status: confirmed**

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

### NEED-003: Build the requested review inventory without hiding or misreading changes

- **Status**: confirmed
- **Statement**: The review resolver must accurately identify the files and
  submodules in the requested Git target. If a Git read needed to establish that
  inventory, its completeness, or a selected file's type fails, the resolver
  must report that failure instead of returning a successful inventory.
- **Verified Trigger**: The investigation reproduced incomplete inventories
  after failed reads, hidden submodules, invalid JSON for control-character
  filenames, incorrect base-branch selection, and classifications taken from
  current files instead of the requested historical objects.

**Acceptance checklist — Status: confirmed**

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

### NEED-004: Determine staged content and merge-message requirements from the selected index

- **Status**: confirmed
- **Statement**: Commit helpers must recognize changes in the caller-selected
  staging area, including recorded submodule versions. They must require a
  generated description for a merge whose proposed Git tree differs from current
  HEAD, and must reject a failed Git read before returning an analysis snapshot.
- **Verified Trigger**: Hidden gitlink changes are reported as
  `empty_staged_changes`; a merge with changed gitlinks receives
  `default_message`; a failed staged-diff read still returns a snapshot.

**Acceptance checklist — Status: confirmed**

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

### NEED-005: Supply complete diffs to commit, PR, and release-note descriptions

- **Status**: confirmed
- **Statement**: `commit-staged`, `pr`, and `release-notes` instructions must
  provide their description generator with the file list and full differences
  for their selected changes, including recorded submodule changes hidden by Git
  display settings.
- **Verified Trigger**: Under three ignore configurations, 30 checks of ten
  prescribed commands across the paired host entries omit gitlinks in upstream
  inputs and include them in the corrected downstream inputs.

**Acceptance checklist — Status: confirmed**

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

### NEED-006: Generate a requirements-quality checklist when plan and tasks are absent

- **Status**: confirmed
- **Statement**: For a selected feature with `spec.md`, the `checklist` skill
  must be able to check requirement quality even if that same feature has no
  `plan.md` or `tasks.md`.
- **Verified Trigger**: A feature containing requirements and spec but no plan
  fails the prescribed prerequisite invocation; the existing path-resolution
  mode resolves it successfully.

**Acceptance checklist — Status: confirmed**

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

### NEED-007: State and enforce onboard's Git prerequisite for each isolation setting

- **Status**: confirmed
- **Statement**: `onboard` must explain when Git is required by workspace
  isolation. Its instructions must not promise that every initialized plain
  directory can run onboard regardless of its isolation configuration.
- **Verified Trigger**: In an initialized non-Git directory, default/enabled
  isolation returns `not_git_repository`; explicit
  `workflow.worktrees: false` permits the existing in-place route.

**Acceptance checklist — Status: confirmed**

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

## Constraints

### CON-001: Deliver upstream fixes to every affected installed entry

- **Status**: confirmed
- **Statement**: Implement the seven repairs in the CodexSpec authoring sources
  and installer so affected Codex/Claude commands, Bash/PowerShell scripts, and
  commit helpers receive the correction through normal distribution/installation.
  Preserve existing worktree isolation and caller-index protections.
- **User Evidence**: The user confirmed the seven-item repair scope and
  cross-surface constraint on 2026-11-30.

**Acceptance checklist — Status: confirmed**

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

### CON-002: Preserve command contracts and user-owned state while repairing defects

- **Status**: confirmed
- **Statement**: Keep existing public command names, supported review selectors,
  diff ranges, configuration defaults, and supported runtimes except where an
  approved correction explicitly changes the faulty behavior. Read all selected
  changes without rewriting user Git ignore settings. Do not stage unrelated
  files, bypass hooks/checks, or fall back to another checkout after an isolation
  failure. Protect documents in an already allocated feature directory from
  replacement by a new-feature creation attempt; authorized edits while
  continuing that feature remain allowed.
- **Basis**: Existing compatibility and safety requirements, confirmed with
  the final checklist on 2026-12-02.

## Decisions

Git flags, tree-comparison methods, filesystem reservation primitives, and
ref-resolution code may be chosen during design, provided they meet the approved
behavior above. The user selected GitHub Actions for native Windows validation
on 2026-12-03. Create the tracking Issue before creating its linked draft PR;
the approved execution includes feature-branch commits and pushes needed to run
and repair CI. Native Windows cases must execute, not merely be collected or
skipped. This approval covers verification and the draft PR, not merging or
publishing a release.

## Out of Scope

### OUT-001: Limit the repair to CodexSpec tools and their delivery

- **Status**: confirmed
- **Statement**: This work does not change the reporting projects' application
  code, Docker images, deployments, or production data; bulk-update their
  CodexSpec installations; add public commands; migrate worktree directories;
  or redesign review policy. Publication, remote pushes, and PR merging remain
  subject to their applicable workflow and authorization.
- **Basis**: Boundary confirmed with the final checklist on 2026-12-02.

## Historical Authority and Relationship

| Source | Applicable confirmed behavior |
|---|---|
| [Review reliability requirements](../2026-0713-2221gs-review-code-reliability/requirements.md), DEC-002–004, DEC-010, DEC-021 and DEC-027–028 | Complete selected scope; accurate Git identities and parents; read failures cannot imply a successful empty review. |
| [Systematic review requirements](../2026-0829-0035hy-review-code-systematic-coverage/requirements.md), NEED-002–004 and CON-001 | Inspect bounded sibling occurrences and preserve read-only review behavior. |
| [Feature worktree requirements](../2026-1003-204985-feature-worktrees/requirements.md), NEED-002–003, CON-002 and DEC-004–005 | Default isolation, explicit opt-out, routed profile writes, no fallback to main, and init's selected-checkout exception. |
| [Unified staged analysis requirements](../2026-1010-21225w-unified-staged-commit-analysis/requirements.md), NEED-002, CON-001–002 and DEC-001–002 | Exact-index analysis, content equality, standalone helper distribution, and the equal-tree merge exception. |
| [Original onboard requirements](../2026-0813-1606fz-onboard/requirements.md), CON-005–006 and OUT-004 | Source-read-only/profile-only work and conditional Git independence; later worktree requirements govern routing setup. |

NEED-007 reconciles onboard's earlier no-Git/no-Git-state wording with the later
confirmed project-maintenance routing requirement. It preserves the original
content and staging boundaries; it does not grant unrelated Git mutation.

The vetted profile constraint
[C-2026-0902-054178-1](../../profile/constraints/C-2026-0902-054178-1-maintainer-validation-before-user-install.md)
requires generation/distribution mechanisms to be validated before user
installation. CON-001's acceptance checks carry that existing constraint forward.

## Implementation Evidence (Not Additional User Requirements)

The investigation baseline contains these relevant sources:

| Surface | Upstream source |
|---|---|
| Feature creation and prerequisites | [Bash scripts](../../../scripts/bash/create-new-feature.sh), [PowerShell scripts](../../../scripts/powershell/create-new-feature.ps1), [prerequisite resolver](../../../scripts/bash/check-prerequisites.sh) |
| Installed script permissions | [Init script copying](../../../src/codexspec/__init__.py) |
| Review scope resolution | [Bash resolver](../../../scripts/bash/review-context.sh), [PowerShell resolver](../../../scripts/powershell/review-context.ps1) |
| Snapshots and prepared-tree checks | [Shared commit runtime](../../../src/codexspec/commit_runtime.py) |
| Description inputs and optional prerequisites | [Commit source](../../../internal/command_templates/sources/commit-staged.md), [PR source](../../../internal/command_templates/sources/pr.md), [Release-notes source](../../../internal/command_templates/sources/release-notes.md), [Checklist source](../../../internal/command_templates/sources/checklist.md), [Onboard source](../../../internal/command_templates/sources/onboard.md) |

Bash/Git runtime defects and fresh-install permissions were reproduced on macOS.
Downstream tool regression checks were rerun successfully in 29 test methods;
the reported 46-method set also contains 17 runtime-image checks. PowerShell
behavior was inspected statically, not executed natively. These observations do
not establish that an upstream repair exists or that its acceptance checks pass.
Downstream patches are evidence, not a requirement to copy their implementation.

## Open Questions

### OPEN-001: Final approval of the detailed checklist and boundaries

- **Status**: resolved
- **Resolution**: On 2026-12-02, the user confirmed all acceptance checklists for
  NEED-001–007 and CON-001, plus CON-002 and OUT-001.
- **User Confirmation**: “确认之前列出的需求清单”
- **Blocks Specification**: no

No unresolved product question remains. Equivalent technical implementations may
be selected during design within these requirements.

## Superseded Entries

None.

## Confirmation Log

### 2026-11-30: Upstream repair scope

- **Summary Presented**: Repair seven verified categories: feature creation,
  executable entry points and installation delivery, review scope parsing,
  staged/merge recognition, description diff inputs, optional checklist plans,
  and onboard isolation prerequisites. Cover authoritative upstream sources,
  both hosts and corresponding platform entry points while preserving isolation
  and index protection.
- **User Confirmation**: “确认以上范围作为上游修复需求，编写需求清单来给我确认”
- **Entries Confirmed**: Repair scope stated in NEED-001–007 and CON-001.
- **Pending**: Proposed acceptance checklists, CON-002 and OUT-001, tracked by
  OPEN-001. Final discovery confirmation has not been given.

### 2026-11-30: Request for precise checklist wording

- **User Direction**: “上述内容表达不够完整准确，导致含义有点模糊让我难以确认。”
  The user requested complete, precise, plain-language descriptions of the
  trigger, affected object, required result, and allowed cases for every item.
- **Authority Effect**: Existing scope confirmation remains valid. The rewritten
  acceptance checklists, CON-002, and OUT-001 still await final confirmation
  through OPEN-001. This request is not approval to advance the workflow.

### 2026-12-02: Final checklist confirmation

- **Summary Presented**: The complete rewritten checklist defines new-feature
  directory/branch collision behavior; installed entry-point permissions; exact
  review target collection; selected-index and merge content recognition;
  complete description diffs; optional checklist plan/tasks; and onboard's
  configuration-dependent Git/worktree prerequisites. It also defines upstream
  delivery, compatibility, user-state protection, and repair exclusions.
- **User Confirmation**: “确认之前列出的需求清单”
- **Entries Confirmed**: NEED-001–007 with all acceptance checklists, CON-001 with
  its acceptance checklist, CON-002, and OUT-001.
- **Open IDs**: OPEN-001 resolved; none remain blocking.
- **Discovery**: Complete. The configured auto-next chain may advance.

### 2026-12-03: Native Windows verification and upstream tracking

- **User Decision**: Use GitHub Actions for the Windows verification gap.
- **Execution Approved**: Prepare CI checks, commit and push the feature branch,
  create a linked draft PR, follow the complete CI matrix, repair failures, and
  record evidence before repeating the final review.
- **Ordering Requirement**: “没问题，但是记得先创建对应的issue然后再创建关联的pr”.
  Create the tracking Issue first and link the subsequent PR to it.
- **Authority Effect**: This adds an execution and verification decision within
  CON-001 and OUT-001. The seven repair requirements remain unchanged.
