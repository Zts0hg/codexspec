# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.7.37] - 2026-12-24

### Changed

- Review local cleanup by feature and select its review cache and local
  Git components independently, in either order.
- Cleanup checks whether the current feature commit was merged. A later
  revert or rollback on the default branch preserves established merge
  evidence. New commits on the feature branch require fresh evidence.
- When the history is inconclusive, you can confirm the merge of a specific
  commit. Removing local data still requires separate approval.
- Cleanup lists ignored files and independent repository roots, checks
  local Git dependencies offline and preserves uncertain work. You can
  deliver selected follow-up changes in a separate commit.
- **Breaking change:** Removing a feature cache deletes its entire review
  directory, including reports, evidence and the ledger. You may need a
  fresh review later. Routine review handoff still removes only disposable
  work after verification.

### Removed

- **Breaking change:** Cleanup no longer deletes remote branches or
  discards unmerged local feature branches.

### Fixed

- On Windows, cleanup can inspect file-based Git remote definitions
  without failing on backslashes in paths.

### For contributors

- The command sources, generated templates, installed helpers and eight
  language editions now describe the same local cleanup workflow.
- Regression tests cover both cleanup orders, nested repositories and
  Windows Git fixtures. The marketplace reference for v0.7.36 is included
  in this release range.

## [0.7.36] - 2026-12-22

### Added

- `review-code` keeps each round's report, findings and evidence together,
  even when two rounds review identical code. `implement-tasks` tracks the
  exact round and its outstanding checks in the feature's review ledger.
- `cleanup --feature <full-feature-name>` lists a feature's rounds, temporary
  files and ledger with their sizes and ownership evidence. It can still
  find verified entries after the branch or worktree has been removed.

### Changed

- Once `cleanup` verifies a merge into the local default branch, you can
  approve all eligible items for that feature or select a subset. Other
  reviews, active flags and unfinished ledger entries no longer block that
  selection. Each removal rechecks the approved item. Standalone reviews
  retain their checks for active use.
- Older caches remain available for inspection and cleanup without migration.
  When a review resumes after an upgrade or its version cannot be verified,
  `implement-tasks` rechecks unfinished work against the code and formal
  records and starts a fresh full review.

### For contributors

- The repository's `pre-push` hook checks installed copies at each outgoing
  branch or tag tip. With the hook installed, product and installation
  updates can land in separate local commits. CI and release checks still
  verify the complete installation.
- Synced the installed commands and helpers, recorded the review workflow
  and added regression tests for cache ownership, selective cleanup and
  pushes with multiple refs. Documented Node discovery and the Ruff version
  used by commit hooks.
- Updated the Claude marketplace entry to point to v0.7.35.

## [0.7.35] - 2026-12-20

### Fixed

- All 28 commands now check available evidence before asking for a decision.
  Clarification and confirmation questions explain why the choice matters,
  separate independent decisions and compare similar options in one scenario.
- `review-code` traces related failures into unchanged callers and carries
  unfinished checks across repair rounds. Final acceptance requires a fresh
  full review. Review reports and `implement-tasks` records include enough
  evidence to read them without the original session or local review cache.

### Changed

- `codexspec scan --upgrade` batches local Git object reads without fetching
  missing objects ahead of time. It preserves the order of file checks and
  the reason reported for the first conflict.
- `cleanup` checks remote transport overrides in the same pass as other Git
  settings and rejects incomplete configuration records.

### For contributors

- Synced the installed commands and recorded the review and clarification
  examples, including two blind comparisons of Chinese questions.
- CI verifies review resources in one Git batch. Tests reuse isolated copies
  of clean installations and repositories, wait for Git maintenance to finish
  and check the specific causes of failures across Git versions.
- Documented how to profile parameterized tests, check fallback causes and
  avoid unplanned network fetches during batch reads.
- Added `cleanup` to the Claude marketplace entry for v0.7.34.

## [0.7.34] - 2026-12-16

### Added

- `$codexspec:cleanup` in Codex and `/codexspec:cleanup` in Claude Code start
  with a read-only inventory of review caches, feature branches and worktrees.
  Use `--cache`, `--branches` or `--feature <full-name>` to narrow the inventory.
  Each approved action is checked again before it runs.
- Project initialization and the Claude plugin include the cleanup helper.
  It runs with Python 3.11 or later and Git without a persistent CodexSpec CLI.

### Changed

- `review-code` and `implement-tasks` now reclaim a review round's disposable
  copies once all users of those copies have finished and the evidence handoff
  has been verified. Interrupted rounds and copies still needed for reproduction
  are retained. Completing a feature leaves its branch and worktree in place.

### Fixed

- Initialization, upgrades and language changes protect local edits to cleanup
  files. Checks for staged deletions respect the destination's case sensitivity.

### For contributors

- The repository installs both cleanup helpers and documents review ownership,
  Git dependencies, installation checks and recovery in the feature records
  and project profile. Windows tests use shorter temporary paths for nested
  Git repositories while preserving the directory structure under test.
- Distribution checks validate the upcoming commands separately from the
  published marketplace menu. The plugin stayed on v0.7.33 during development.

## [0.7.33] - 2026-12-12

### Changed

- `implement-tasks` lets you take quick notes during development. Before delivery,
  it now reads, edits and rechecks both feature records against the evidence.
  Unresolved record issues block completion without changing the code review verdict.
- `review-code.md` keeps each formal report, interrupted rounds and unique findings
  with their sources. Full validated JSON stays in the external review store.
  When updating older records, the workflow checks inline copies for unique
  evidence before removing redundant content.

### Fixed

- Automatic knowledge commits now prepare a complete Git index lock before
  acquiring it and verify ownership before cleanup. This protects another
  writer's lock if the filesystem reuses an identifier.

### For contributors

- Release preparation runs static checks separately and leaves the full local
  test suite to the commit hook. CI runs platform tests in parallel, keeps
  coverage and timing reports, and isolates nested test reports and Git fixtures.
- Marketplace updates can reuse full verification for the exact published source.
  CI independently checks the referenced tag, CLI version, hooks and files.
  Incomplete evidence triggers full verification.
- Updated the repository's installed commands and templates, documented separate
  dogfooding commits, and recorded the CI audit, recovery steps and review results.
  The previous marketplace update points to v0.7.32.

## [0.7.32] - 2026-12-10

### Added

- Feature-local `implementation.md` and `review-code.md` records preserve significant
  implementation work, repair attempts, verification and formal review rounds, with
  current status at the top and links between findings, treatments and re-review.
- New implementation and review record templates are installed for Claude, Codex
  and combined projects.

### Changed

- Resuming implementation continues unfinished work and preserves feature history,
  round identifiers and completed tasks across command invocations. Missing runtime
  state requires fresh review evidence and explicit disclosure of historical gaps.
- Implementation and auto-dev require complete, faithful and linked process records
  as well as a passing code review before reporting complete delivery. Code verdicts
  and delivery status are reported separately.
- Fresh code reviewers exclude only the selected feature's two validated process
  records from their evidence while retaining their inventory entries. Other selected
  files remain in scope. Publishing genuine review records avoids another code review
  only when all other review evidence is unchanged.

### For contributors

- Added installation and instruction regressions for continuous records, review
  isolation and delivery checks, with implementation and review evidence.
- Updated English workflow documentation and marketplace metadata for the preceding
  v0.7.31 release.

## [0.7.31] - 2026-12-04

### Fixed

- Feature creation rejects occupied feature directories and branch names before
  writing requirements. Failed and concurrent creation attempts preserve existing
  content, and symbolic links or Windows junctions cannot redirect feature writes
  outside the selected workspace. Explicit recovery of an owned creation remains
  available.
- Installed Bash entry scripts retain executable permissions in fresh projects,
  installation updates and published packages.
- Review scope collection stops when required Git reads fail, includes submodule
  changes despite ignore settings, and preserves exact special-character paths.
  Branch names containing slashes, branch/tag name collisions, historical file
  types, current type replacements and invalid arguments are handled correctly.
- The commit helper recognizes staged submodule additions, updates and deletions,
  preserves alternate-index isolation, and distinguishes contentful merges from
  merges that only connect history. Failed Git reads cannot authorize a commit.
- Commit messages, PR descriptions and release notes collect submodule changes
  even when local Git settings would ordinarily hide them.
- Requirement checklists work when the selected feature has `spec.md` but no
  `plan.md` or `tasks.md`; those later documents remain optional context.
- Onboarding states its Git requirement consistently: default worktree isolation
  requires a Git repository, while explicitly disabled isolation permits plain
  directories. Profile writes wait until the applicable prerequisites are met.

### For contributors

- Added a repository-only release workflow with patch-version preparation,
  guarded commits, exact-commit CI verification and recoverable publication.
  The publisher now checks, builds, uploads and tags without editing versions or
  creating commits; internal maintenance commands stay outside user packages.
- Added runtime, installation, packaging and release regressions, with mandatory
  native Windows junction checks in the six-job Linux/macOS/Windows CI matrix.
- Updated marketplace metadata for the preceding v0.7.30 release.

## [0.7.30] - 2026-11-30

### Changed

- Installation updates reconcile the recorded managed-file list with the target
  version to retire obsolete entries across Claude and Codex. Local edits,
  unrelated custom files and unselected integrations remain protected.
- **Breaking:** Existing installations require valid installation metadata.
  Missing or invalid inventories preserve existing content and produce a
  diagnostic; installations created before metadata are outside migration support.
  Fresh installations create verified inventories automatically, and supported
  recorded installations retain upgrades without a prerequisite CLI update.
- Synchronized the supported 27-command catalog, workflow guidance and current
  documentation across all eight languages. Standard workflow behavior and
  automation defaults remain unchanged.

### Removed

- **Breaking:** Removed the standalone `quick` command and its Claude/Codex entry
  points without an alias or replacement shortcut.

### Fixed

- Installation updates validate ownership records, affected Git state and unsafe
  filesystem paths before retirement. Failed or incomplete updates cannot publish
  a complete successful installation record.

### For contributors

- Added retirement, preservation, metadata-failure and previous-caller protocol
  regressions, including native Windows reparse-point diagnostics, plus confirmed
  requirements and verification records.
- Recorded independent temporary-directory handling for nested pytest processes.
- Updated marketplace metadata for the preceding v0.7.29 release.

## [0.7.29] - 2026-11-29

### Added

- Automatic distill creates a separate local commit for each invocation's actual
  profile changes, during development and after successful implement-tasks,
  commit-staged and PR-description generation. Unchanged output creates no empty
  commit; manual distill leaves staging and commit timing to the user.
- Recoverable distill-content commit failures receive bounded automatic retries.
  If submission cannot finish safely, knowledge is retained and the original
  workflow continues with its result intact. Existing manual changes, staging
  and completed business commits remain protected; no remote publication is added.

### Changed

- Requirement discovery verifies relevant implementation and dependencies, reuses
  project history and retrieves accessible facts before asking the user. Questions
  distinguish verified behavior, confirmed intent and unresolved assumptions.
- With automatic stage advancement enabled, discovery resolves foreseeable user
  decisions needed by later specification, design, planning and implementation
  stages before final confirmation. Normal staged clarification remains available
  when disabled, and newly discovered material choices still require user input.

### For contributors

- Added owned-capture checkpoints, private analysis indexes and guarded local
  finalization to the standalone runtime and auto-dev adapters, with native-hook,
  path, staging, interrupted-publication and replay protection.
- Synchronized authored commands, distribution templates, installed helpers and
  project contexts. Added feature documents and regression coverage for discovery
  and knowledge version management, plus reusable storage and recovery guidance.
- Updated marketplace metadata for the preceding v0.7.28 release.

## [0.7.28] - 2026-10-31

### Fixed

- Closed file descriptors after POSIX distill-review session writes and exclusive
  profile installs, including failure paths, so repeated reviews no longer
  accumulate open descriptors.

### For contributors

- Added descriptor-lifetime and fault-injection regression tests, with confirmed
  requirements, design, and verification records for the distill-review fix.
- Clarified the project's push policy: run applicable local checks before every
  push and monitor any triggered remote CI/CD; require all checks on the current
  PR head before merging.
- Updated marketplace metadata for the preceding v0.7.27 release.

## [0.7.27] - 2026-10-19

### Changed

- Running `$codexspec:config` without arguments now shows separate project
  metadata and adjustable-setting tables before asking what to do. Each row
  explains its purpose, default or fallback rule, and current value, including
  effective defaults for settings absent from the configuration file.
- Added links to the published Todo and bookkeeping example projects across
  all eight root README languages.

### For contributors

- Synchronized the authored config command, public template, and Claude/Codex
  installed copies; added focused tests and confirmed feature records.
- Updated marketplace metadata for v0.7.26 and corrected the historical
  command-description proposal baseline.
- Allowed the concurrent blueprint CLI test more time for Git commands on
  busy development machines.
- Extended the guarded commit timeout for long running project hooks while
  retaining the existing timeout for other Git commands.

## [0.7.26] - 2026-10-18

### Changed

- Clarified descriptions for all 28 workflow commands so users can identify each
  command's purpose and result from compact, informative text in command pickers.
  Descriptions reflect current behavior and distinguish neighboring workflow stages.
- Synchronized descriptions in English, Simplified Chinese, Japanese, Korean,
  German, French, Spanish and Brazilian Portuguese across Claude commands, Codex
  skills and command listings.

### For contributors

- Recorded the approved wording and supporting requirements, design and
  verification evidence; updated description assertions in integration and
  packaging tests, including YAML parsing that accepts quoted descriptions.
- Updated marketplace metadata for the preceding v0.7.25 release.

## [0.7.25] - 2026-10-17

### Added

- Discover project installations with `codexspec scan <path>`. Offline, read-only
  scanning includes hidden and nested projects and worktrees, reports recorded
  versions and actual content consistency, and identifies incomplete scans.
- Upgrade discovered projects with `--upgrade`, choosing each project or all
  remaining projects; use `--upgrade --yes` for automatic selection. One latest
  stable release is prepared in an isolated environment without replacing the
  global CLI. Affected local modifications or uncertain preservation skip the
  whole project with an explicit reason, including in automatic mode.
- Successful verified installations record the version, managed-file list and
  checksums. Legacy projects can upgrade without manual metadata migration;
  same-version content mismatches remain repairable. Configuration and
  project-owned content are preserved, and newer versions are not downgraded.

### Changed

- Refreshed English and seven translated READMEs and documentation sites with
  current capabilities, Codex desktop installation, stage review behavior,
  historical decision reuse and native-language explanations.
- Added eight-language light/dark workflow diagrams shared by READMEs and the
  documentation site.

### For contributors

- Added repository-only Codex documentation translation and semantic-review
  skills, shared maintenance rules, and workflow-diagram generation and checks.
  These maintenance tools remain outside user-project installation and packages.
- Added installation discovery, migration, preservation and cross-platform CLI
  tests, plus requirements, design and review records. Strengthened checks for
  documentation paths, generated resources and package boundaries.
- Updated marketplace metadata for the preceding v0.7.24 release and documented
  guarded release commits and recovery procedures.

## [0.7.24] - 2026-10-12

### Added

- Review standards now live in shared resources with a compact index, common rules,
  seven review dimensions, and language/framework checklists loaded when relevant.
  Reviews can expand coverage as actual behavior reveals unchanged dependencies or
  cross-language boundaries.
- Added default-on `workflow.auto_maintenance` and
  `codexspec config --auto-maintenance on|off`. The setting controls automatic
  implementation of substantiated maintenance suggestions independently of
  `auto_next`; suggestions remain visible when automatic implementation is off.

### Changed

- Selected-change reviews follow five passes through scope, contracts, behavior,
  risks and verification. Defect admission requires reachable triggers, attributable
  changes and concrete impact, and checks upstream guarantees and contrary evidence
  to avoid speculative defensive fixes.
- Repair workflows independently verify maintenance benefit and behavioral
  compatibility, retain unfinished work, and require a fresh complete review.
  Strict defect gates and whole-code quality assessment scoring are preserved.
- Codex and Claude share `.codexspec/review-code/`. Installation preserves project
  edits and extensions unless replacement is requested, validates the destination
  group before copying, and ships complete byte-identical resources.

### For contributors

- Mapped all 87 source-checklist items to general or conditional language checks;
  added configuration, report, installation, package and six offline evidence cases.
  The offline cases do not measure live-model review reliability.
- Updated eight-language user references, synchronized command installations and
  documented plugin root/component paths and the tag-first marketplace transition.
- Made Windows plugin fixtures explicitly read UTF-8 and compare symbolic-link
  targets using their observed before/after state.
- Updated marketplace metadata for the preceding v0.7.23 release.

## [0.7.23] - 2026-10-11

### Added

- Codex and Claude now receive guidance to recall relevant `.codexspec/specs/`
  history before substantive decisions and questions, in ordinary conversation
  and SDD workflows. Claude plugin startup provides the same guidance without
  requiring project initialization or a persistent CodexSpec CLI.
- Historical recall distinguishes unchanged requirements, later additions, and
  explicit changes while always honoring the user's latest explicit decision.
  Reading depth follows the task; sufficient background is reused to reduce
  repeated questions and unnecessary searches.

### For contributors

- Added context installation, policy, plugin, and package coverage, plus the
  feature's requirements, design, planning, and verification records. Validation
  distinguishes instruction delivery from measured autonomous-agent effectiveness.
- Replaced machine-specific usernames and paths in documentation examples with
  generic placeholders.
- Updated marketplace metadata for the preceding v0.7.22 release.

## [0.7.22] - 2026-10-11

### Fixed

- Invalid auto-dev helper requests no longer create the shared branch or worktree.
  Request validation now runs before ownership or workspace mutations.
- Auto-dev follow-up operations require the existing workspace instead of silently
  recreating it. Ownership renewal, assertion and release work without initializing
  a workspace; acquisition still creates one when needed.

### For contributors

- Added 24 regression cases covering invalid requests, ownership operations,
  missing workspaces and successful acquisition.
- Updated marketplace metadata for the preceding v0.7.21 release and documented
  the release procedure using guarded commits.

## [0.7.21] - 2026-10-11

### Added

- Codex and Claude project context, plus Claude plugin startup, now explicitly
  route authorized commits through `commit-staged` for complete messages based
  on the exact staging area.
- A shared commit guard ships with initialized projects and the Claude plugin.
  Direct commits require Git and Python 3.11+, without a persistent CodexSpec CLI.

### Changed

- Auto-dev feature commits and blueprint updates prepare their own indexes before
  staged analysis and pass complete messages to finalization. Existing ownership,
  path, locking and recovery protections remain in force.
- Contentful automatic merges wait for staged analysis and verification.
  History-only merges retain Git's default message while validating content and
  parents; fast-forwards create no commit. Hooks, signing and signoff are preserved.
- **Breaking for custom helper clients:** hidden commit and merge protocols now
  require analyzed snapshots or preparation IDs and complete messages. Refresh
  command installations together with the runtime. Changed staged content requires
  fresh preparation and analysis, including after hook modifications.

### Fixed

- Git stdin preserves exact UTF-8 bytes on Windows, preventing newline translation
  from changing prepared blueprint content or commit messages.

### For contributors

- Added regression coverage for staging isolation, stale analysis, native hook and
  signing behavior, merge options, recovery, CLI-free installation and UTF-8 transport.
- Synchronized command installations and documentation, and recorded the confirmed
  requirements and verification evidence.
- Updated plugin marketplace metadata for the preceding v0.7.20 release.

## [0.7.20] - 2026-10-10

### Changed

- **Breaking:** Renamed `spec-to-plan` to `design-to-plan` to match the confirmed
  design-to-plan stage. The old command is removed without an alias or forwarding
  entry. Update explicit invocations and custom automation to the new name.
- Workflow handoffs, command discovery, translations, and current documentation
  use the new name. Planner inputs, legacy-artifact handling, `plan.md` output,
  review behavior, and the existing Quick sequence are unchanged.
- Claude and Codex installation updates retire the selected integrations' old
  runnable entries after the replacement is available, preserve unrelated files,
  and report replacement or cleanup failures explicitly.

### For contributors

- Removed orphaned nested helper-script copies from the repository while retaining
  the active installed helper locations.
- Added installation-retirement and failure-path regressions; synchronized generated
  command artifacts and eight-language documentation.
- Recorded guidance for keeping repository-sensitive test fixtures outside Git checkouts.
- Updated plugin marketplace metadata for the preceding v0.7.19 release.

## [0.7.19] - 2026-10-09

### Added

- Review repair loops now reuse coverage for unchanged, unaffected evidence through
  `review-code --incremental-from`, while final acceptance still requires a fresh
  complete-feature review with a PASS verdict.
- Added `review.decided_by` and `codexspec config --decided-by reviewer|ask`.
  The default `reviewer` mode keeps existing defect admission; `ask` lets users
  resolve out-of-context scenarios once through confirmed OUT/CON requirements.
- Implementation loops retain neutral follow-up obligations and root-cause classes
  outside the repository, escalating recurring classes into systematic debugging.

### Changed

- **Breaking:** Review-result envelopes now use schema 3. Schema-1/2 results are
  rejected; update command installations and result consumers together. The
  resolver manifest schema remains unchanged.
- Verification mirrors require independent Git metadata, copied dependencies and
  imports resolved inside the mirror. Reviewers use fresh contexts as direct
  children of the coordinator on both supported hosts.

### Fixed

- Decision-mode configuration writes preserve unrelated YAML values and line endings
  across supported block, flow, quoted, null, alias and explicit-key layouts.
  Configuration display uses the writer's validation rules.
- An unusable incremental baseline falls back to a complete review. Incremental
  obligations are permitted by the reviewer isolation rules without exposing prior
  findings or conclusions.

### For contributors

- Live eval adapters parse successful host stdout separately from diagnostic stderr
  and reject nonzero host exits. Schema-3 parser, workflow, configuration and
  localization tests cover the updated contracts.
- Updated eight-language documentation, generated command forms and acceptance
  evidence; recorded checks for relocated Python environments.
- Updated plugin marketplace metadata for the preceding v0.7.18 release.

## [0.7.18] - 2026-10-04

### Added

- Ordinary features now use one Git worktree per feature by default, under the sibling
  `<repository-name>-codexspec-worktrees/<full-feature-name>` directory. Existing feature
  workspaces are reused and retained after completion.
- Added checkout-local `workflow.worktrees` configuration and `codexspec config --worktrees`
  controls. Only literal YAML `false` disables ordinary worktree isolation.
- Added isolated maintenance workspaces for standalone project edits, shared workspace
  routing across all 28 commands, and recoverable feature preparation. Creation compares
  local and fetched remote main by ancestry; divergent histories merge in the new worktree
  and require verification before development continues.

### Changed

- **Breaking:** Ordinary workflow writes now leave the main checkout untouched by default.
  Blueprint and auto-dev retain their fixed shared worktree model, but use the same new
  sibling parent directory. Earlier directory layouts have no migration layer.
- Configuration changes take effect in their destination checkout and propagate to other
  checkouts through Git integration. First-time initialization and installation updates
  continue to operate on the explicitly selected checkout.

### Fixed

- Worktree configuration edits preserve UTF-8 content, comments, and LF/CRLF line endings,
  including exact-byte round trips when toggling an existing setting.

### For contributors

- Git test fixtures now require explicit commit identity, and test launchers align CLI
  lookup with the selected Python environment. Cleanup and file-mutation regressions cover
  disappearing temporary locks, timestamp granularity, and Windows text handling.
- CI collects all six OS/Python test results independently of lint; package builds require
  both lint and the full matrix to pass.
- Updated plugin marketplace metadata for the preceding v0.7.17 release.

## [0.7.17] - 2026-10-03

### Added

- Added a manual distill review workspace: `/codexspec:distill review` (and a bare
  `/codexspec:distill`) opens a packaged, fully offline HTML page — a three-column
  layout (review queue / working surface / staged-change ledger) in the project design
  system, with state-grouped queues, byte-identical final-Markdown previews gated per
  control, destructive-action second confirmations, a keyboard map with no
  terminal-operation key, adaptive single-line fields, and 13 display-language
  catalogs. The workspace ships as three static assets plus catalogs: no CDN, no
  network calls, strict CSP.
- Added the deterministic review runtime (`src/codexspec/distill_review/`): a
  field-aware, lossless record codec; a review domain with preview-before-stage and
  byte-symmetric vetting gates; a token-protected loopback HTTP carrier; a recoverable,
  Git-excluded draft store with a single-writer lease; and a journaled, hash-guarded,
  all-or-nothing batch application with crash recovery.
- Added the hidden `_distill-review-helper` CLI (HTML and text modes, `--manifest`
  proposals, `--discard-draft` escape) that the distill command drives; auto-distill
  never invokes either interactive carrier.
- Added six project profile records distilled from the review loop, including one
  marked consolidation cluster awaiting human review in `/distill review`.

### Changed

- Documentation command tables now list `distill`, `evolve`, and `onboard` with the
  distill guide in all eight languages.
- The pre-commit pytest hook reruns the suite in the project's own environment
  (repository `.venv`, the current interpreter when pytest is importable, or
  `uv run`) instead of requiring `uv`, and CI now runs the distill-review suites
  on every platform, including Windows.

## [0.7.16] - 2026-09-07

### Added

- Profile records in `.codexspec/profile/` are now stored as `<id>-<slug>.md`: the
  unchanged record id stays the sole uniqueness carrier (conflict-free parallel-branch
  merges preserved), and a semantic slug derived from the record title (lowercase ASCII
  kebab, at most 50 characters, English rendering for non-ASCII titles, bare-`<id>.md`
  fallback) makes each record's topic readable from a directory listing. The id, the
  `### <id>: <title>` heading, and `[[id]]` cross-links are unchanged; existing records
  are not migrated.

## [0.7.15] - 2026-09-07

### Added

- Added a maintainer-only shared command fragment mechanism
  (`internal/command_template_fragments.py`): per-command sources opt in, standalone
  `<!-- CODEXSPEC:INCLUDE name.md -->` lines pull literal bytes from shared fragments,
  `--write` atomically syncs `templates/commands/`, and the read-only `--check` /
  `--check-distribution` modes gate CI and the release script.
- Added an Expression Standard section to every command template, rendered from one
  shared fragment: hand-off reader perspective, proposition preservation, per-surface
  required content, term definitions before use, honesty over agreeableness, and
  declared binding-ness.
- Added packaging archive tests enforcing the distribution boundary: maintainer
  authoring files never ship, packaged commands carry no unresolved directives, and
  duplicate archive members are rejected.
- Added `.gitattributes` (`* text=auto eol=lf`) so byte-level distribution checks
  materialize identically on every platform.

### Fixed

- Fixed Windows CI failures: `codexspec init` now copies helper scripts in binary mode
  (no CRLF divergence from the LF-pinned worktree), and fragment file-stability checks
  compare Windows-safe stat fields while still detecting real mid-read mutations.

### For contributors

- To opt a command into shared fragments: create
  `internal/command_templates/sources/<command>.md` with `CODEXSPEC:INCLUDE` lines,
  then run `uv run --locked python internal/command_template_fragments.py --write`;
  CI and the release script reject stale output.
- Updated plugin marketplace metadata for v0.7.15.

## [0.7.13] - 2026-08-29

### Added

- Added systematic cross-module contract coverage and explicit review-partition tracking to
  `review-code` defect-gate mode.
- Added bounded root-cause variant searches so equivalent callers, implementations, adapters,
  entry surfaces, and symmetric paths are checked in the same review round.
- Added neutral post-repair verification obligations and target fingerprints for independently
  closing review findings across repair rounds.

### Changed

- **Breaking:** Upgraded the `review-code` defect-gate result envelope to schema v2; schema-v1
  results are now rejected by the `implement-tasks` repair gate.
- Updated `implement-tasks` to preserve objective coverage and follow-up obligations while still
  requiring every fresh reviewer to repeat the complete review.

### For contributors

- Added source-independent review evaluations for multi-surface contracts, related defects,
  continued coverage after an early finding, incomplete coverage, and clean changes.
- Updated plugin marketplace metadata for v0.7.12.
