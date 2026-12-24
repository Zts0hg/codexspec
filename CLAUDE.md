<!-- markdownlint-disable MD041 -->
@.codexspec/memory/constitution.md
@docs/internal/repository-layout.md

# CLAUDE.md - CodexSpec Development Guide

This document provides comprehensive context and guidelines for Claude Code when working on the CodexSpec project itself.

## Project Overview

**CodexSpec** is a Requirements-First SDD toolkit for Claude Code. It is a Python CLI tool that can be installed via `uv tool install` and provides structured slash commands for AI-assisted software development.

### Purpose

CodexSpec helps developers:

- Establish project principles through a constitution
- Create detailed specifications focused on "what" and "why"
- Generate technical implementation plans
- Break down plans into actionable tasks
- Execute implementations systematically
- Validate quality through checklists and analysis

### Technology Stack

- **Language**: Python 3.11+
- **CLI Framework**: Typer (with Rich for formatting)
- **Package Manager**: uv
- **Build System**: Hatchling
- **Testing**: pytest
- **Linting**: ruff

## CI verification and release preparation

See [the maintainer CI reference](internal/references/ci.md) for check selection,
trusted source evidence, complete matrix obligations, test timing artifacts and
continuous recovery from external failures. Static release preparation uses the
manual hook stage; the native guarded commit owns its full serial suite once.

## Architecture

### CLI Architecture

The CLI is built using Typer and follows a modular structure:

```python
# Main entry point
app = typer.Typer(
    name="codexspec",
    help="CodexSpec - A Requirements-First SDD toolkit for Claude Code",
)

# Commands
@app.command()
def init(...): ...

@app.command()
def check(...): ...

@app.command()
def version(...): ...

@app.command()
def config(...): ...  # NEW: Configuration management
```

### Internationalization (i18n) Architecture

CodexSpec uses **LLM-based dynamic translation** for internationalization instead of maintaining multiple template translations.

**Core Concept**: Keep templates in English, let Claude translate at runtime based on user's language preference.

**Implementation**:

1. `src/codexspec/i18n.py` - Language utilities (normalization, validation)
2. `.codexspec/config.yml` - Per-project language configuration
3. Template `## Language Preference` section - Instructs Claude to check config

**Language Configuration**:

```yaml
# .codexspec/config.yml
version: "1.0"
language:
  output: "zh-CN"  # Output language
  commit: "zh-CN"  # Commit message language (defaults to output)
  templates: "en"  # Always "en"
project:
  ai: "claude"
  created: "2025-02-15"
```

**Template Pattern**:

```markdown
## Language Preference

**IMPORTANT**: Before proceeding, read the project's language configuration from `.codexspec/config.yml`.
- If `language.output` is set to a language other than "en", respond and generate all content in that language
- If not configured or set to "en", use English as default
- Technical terms (e.g., API, JWT, OAuth) may remain in English when appropriate
```

**Benefits**:

- Zero translation maintenance overhead
- Template updates benefit all languages immediately
- Context-aware translations via Claude
- Supports any language Claude understands

### Constitution Language

The `constitution.md` file is generated in the language specified by `language.output` configuration. This is an intentional design decision:

- Claude can understand constitution files in any major language (English, Chinese, Japanese, Korean, etc.)
- A single file avoids synchronization issues between multiple language versions
- Teams should use a consistent working language for collaboration

**Design Rationale**:

1. Prevents content inconsistency across multiple file versions
2. Claude and other major AI models have sufficient multilingual understanding capabilities
3. Reduces maintenance overhead by eliminating the need to manage multiple translations

If an English reference version is needed for international teams, a manual translation copy can be created.

### Slash Command System

Slash commands are Markdown files with YAML frontmatter:

```yaml
---
description: Command description
handoffs:
  - agent: claude
    step: Description of what the agent should do
---

# Command Title

## User Input
$ARGUMENTS

## Instructions
...
```

### Spec Directory Naming Scheme

Spec directories use a **timestamp + random suffix** naming scheme to ensure uniqueness across parallel development branches:

**Format**: `{YYYY-MMDD-HHMM}{random}-{feature-name}`

| Component | Description | Example |
|-----------|-------------|---------|
| `YYYY` | 4-digit year | 2025 |
| `MM` | 2-digit month | 03 |
| `DD` | 2-digit day | 21 |
| `HH` | 2-digit hour (00-23) | 14 |
| `MM` | 2-digit minute (00-59) | 30 |
| `{random}` | 2 random chars [a-z0-9] | k7 |

**Example**: `2025-0321-1430k7-user-authentication`

```
2025-0321-1430k7-user-authentication
│    │     │   ││
│    │     │   │└── Random suffix (2 chars)
│    │     │   └─── Minute (30)
│    │     └─────── Hour (14)
│    └───────────── Month-Day (0321)
└────────────────── Year (2025)
```

**Benefits**:

- **Uniqueness**: Timestamp + random suffix eliminates conflicts in parallel development
- **Sortability**: Directories sort chronologically by name
- **Readability**: Human-readable timestamp with hyphen separators
- **Compatibility**: Old sequential format (001-xxx) coexists with new format

**Generation Command**:

```bash
TIMESTAMP=$(date +"%Y-%m%d-%H%M")
RANDOM_SUFFIX=$(head /dev/urandom | LC_ALL=C tr -dc 'a-z0-9' | head -c 2)
PREFIX="${TIMESTAMP}${RANDOM_SUFFIX}"
```

**Regex Validation**: `^\d{4}-\d{4}-\d{4}[a-z0-9]{2}-[a-z0-9-]+$`

### Template Processing

When `codexspec init` is run:

1. Creates `.codexspec/` directory structure
2. Creates `.claude/commands/` directory
3. Copies slash command templates
4. Creates default constitution
5. Creates project CLAUDE.md
6. Copies helper scripts (bash and powershell)
7. Initializes git (optional)

### Maintainer-Only Shared Command Fragments

Distributed consumers still receive complete files from `templates/commands/`; `codexspec init` and command execution do not parse fragment directives. Shared fragments are an optional, maintainer-only authoring path:

- A command opts in only when `internal/command_templates/sources/<command>.md` exists.
- Opted-in sources may use a standalone `<!-- CODEXSPEC:INCLUDE <relative-fragment-path> -->` line to insert literal bytes from `internal/command_templates/fragments/`.
- Fragments are parameterless and cannot include other fragments.
- Run `uv run python internal/command_template_fragments.py --write` after editing an opted-in source or fragment. This updates the same-named complete file under `templates/commands/`.
- Run `uv run python internal/command_template_fragments.py --check-distribution` for a read-only source/output plus Claude/Codex self-bootstrap check. Tests, CI, and release automation use read-only checks and never repair stale output.
- Commands without a same-named internal source remain directly maintained in `templates/commands/`.
- The existing plugin-only `review-python-code.md` and `review-react-code.md` artifacts are retained for compatibility and remain outside fragment ownership and template-derived comparison.

The internal authoring sources are excluded from wheel and sdist contents. Selecting or extracting shared content is a separate maintainer decision; the mechanism does not migrate commands automatically.

### Git Branch Safety Check

**Feature**: Automatic branch detection and creation prompt for new feature development.

**Purpose**: Prevent accidental development on main/master branches by prompting users to create a feature branch.

**Affected Commands**:

- `/codexspec:specify` - Requirement clarification
- `/codexspec:generate-spec` - Spec generation

**Behavior**:

1. When executing these commands on a main branch (`main` or `master`), the system prompts:
   - "创建新功能分支（推荐）" - Create and switch to a new feature branch
   - "在当前分支继续工作" - Continue on current branch
   - "取消操作" - Cancel operation

2. If user chooses to create a branch:
   - Prompts for feature name
   - Generates branch name: `{YYYY-MMDD-HHMM}{random}-{feature-name}`
   - Creates and switches to the new branch

3. Gracefully handles:
   - Non-git environments (skips check)
   - Feature branches (no prompt)
   - Custom main branch names via configuration

**Configuration** (`.codexspec/config.yml`):

```yaml
git:
  main_branches:
    - "main"
    - "master"
    - "develop"  # Add custom main branches
  branch_check_enabled: true  # Set to false to disable
```

**Implementation**: The check is implemented as a `## Git Branch Safety Check` section in the command templates, executed before `## Instructions`.

### Auto-Next Chain Advance

**Feature**: When `workflow.auto_next` is enabled, the SDD pipeline advances to the next command automatically once the current stage passes, instead of requiring manual triggering between stages.

**Affected Commands**: `/codexspec:specify`, `/codexspec:generate-spec`, `/codexspec:spec-to-design`, `/codexspec:design-to-plan`, `/codexspec:plan-to-tasks` each gain an `## Auto-Next Chain Advance` section. `/codexspec:implement-tasks` is the terminal stage (nothing auto-fires after it).

**Chain**: `specify → generate-spec → spec-to-design → design-to-plan → plan-to-tasks → implement-tasks`.

**Pass gate**:

- `generate-spec` / `spec-to-design` / `design-to-plan` / `plan-to-tasks`: the command's built-in review loop Overall Status is `PASS` or `PASS_WITH_WARNINGS`. (`NEEDS_REVISION` / `BLOCKED` stops the chain and returns control to the user.)
- `specify`: has no review loop; the gate is the user's explicit confirmation that requirements discovery is complete (the **final** stage summary, not each intermediate one).

Before each advance the agent emits one notice line (e.g. `auto_next: review passed → invoking /codexspec:design-to-plan`). For `plan-to-tasks`, the existing `analyze` auto-invoke runs first: it auto-remediates deterministic inconsistencies (conforming spec/plan/tasks to `requirements.md`, which it never modifies) and remains non-blocking (does not block `implement-tasks`); the jump into `implement-tasks` proceeds with no confirmation prompt.

**Configuration** (`.codexspec/config.yml`):

```yaml
workflow:
  auto_next: true   # Default false (opt-in). Only literal `true` enables.
```

**Implementation**: A conditional `## Auto-Next Chain Advance` section in the command templates, mirroring the `## Automatic Cross-Artifact Analysis` pattern in `plan-to-tasks`. Edit `templates/commands/`; the `.claude/commands/codexspec/` and `.agents/skills/codexspec-*/` forms are regenerated from templates (do not hand-edit the derived copies).

### First-Class Design Stage: spec-to-design

**Feature**: A dedicated **design** stage inserted between `spec` and `plan`, so the authoritative chain is `requirements → spec → design → plan → tasks`. It closes the "front-half design layer" gap where `design-to-plan` used to conflate *what the system is* (architecture, components, interfaces, design decisions) with *how to build it* (phases, ordering, verification).

- **`/codexspec:spec-to-design`** (new) reads `requirements.md` + `spec.md`, produces `design.md` as a first-class traceable artifact (every component/interface/data change/decision carries `Covers: REQ-xxx`), and embeds its own review loop (`review-design`) + `auto_next` (→ `design-to-plan`). It acts as a **constrained system designer** and stops rather than change confirmed product intent.
- **`/codexspec:review-design`** (new) is symmetric with `review-spec`/`review-plan`/`review-tasks` (same Severity/Status/**Compatibility Score** formula), saving `review-design.md`.
- **`design.md`** uses a single `templates/docs/design-template.md` — a fixed core (Architecture & Components, ADR-lite Key Design Decisions, Requirements Coverage) plus **on-demand** optional sections (data models, API/interface contracts, sequence/data flow, cross-cutting design, risks). Output scales with complexity; no simple/detailed two-tier split.
- **`design-to-plan` narrowed** to an implementation planner that consumes `design.md`; plan components carry `Covers: REQ-xxx; Design: <design component>` (ultimate REQ anchor + immediate upstream pointer, extending the existing `tasks` notation). The plan templates were slimmed — the design-only sections (Architecture / Component Structure / Data Models / API Contracts / ADR-style Decisions) moved to `design.md`.
- **Authority order** across the affected commands is `requirements > spec > design > plan > tasks` (design ranked below the constitution/verified-facts authority, above the plan). `generate-spec` auto_next now targets `spec-to-design`; `plan-to-tasks` / `implement-tasks` read `design.md`; `analyze` deepened its chain to `confirmed → REQ → design → plan → task`; `review-plan` / `review-tasks` gained `design` in their authority order. `review-code` and both constitutions are untouched.

**Implementation**: Edit `templates/commands/spec-to-design.md` / `review-design.md`, `templates/docs/design-template.md`, and the design-aware edits to `generate-spec` / `design-to-plan` / `plan-to-tasks` / `analyze` / `implement-tasks` / `review-plan` / `review-tasks` and the slimmed `plan-template-{simple,detailed}.md`; register both commands in `installer.py` (core). The `.claude/commands/codexspec/` and `.agents/skills/codexspec-*/` forms are regenerated from templates (do not hand-edit the derived copies).

### Self-Evolution: Distill & Evolve

**Feature**: Capture reusable knowledge produced during work and (optionally) contribute it back to CodexSpec itself. Two distributed commands plus a project-level store:

- `/codexspec:distill` — extract reusable, **cross-feature** knowledge (constraints, conventions, pitfalls, cross-feature/architectural decisions, metacognitive strategies, and multi-step runbooks) from an interaction into `.codexspec/profile/` (six category directories — `constraints/` `conventions/` `pitfalls/` `decisions/` `strategies/` `runbooks/`, one record per file). Each record separates the `claim` from its `evidence`, and files are mutated only via add/replace/remove with git history as the audit ledger. Bounded by the requirements-as-truth test ("would a single feature's `requirements`/`spec`/`plan` record it?" → yes = leave it there); there is no feature-local tier.
- `/codexspec:evolve` — compile **vetted** profile sediment into a SKILL.md / command-template draft and contribute it upstream via a **human-reviewed PR** (confirms before any push; edits only `templates/`, never the install artifact).

**Manual Distill Review**: `/codexspec:distill review` (and a direct `/codexspec:distill` with no new segment) uses a packaged, offline HTML workspace by default. The Agent prepares optional semantic proposals, then the hidden `_distill-review-helper` owns a token-protected `127.0.0.1` service, structured edits with exact final-Markdown preview before staging, recoverable Git-excluded drafts, one-writer locking, write-boundary source-hash checks, and journaled all-or-nothing application. Structurally damaged drafts are retained until an explicit discard. An explicit text mode calls the same domain and transaction code. Auto-distill never invokes either interactive carrier.

**Auto-Distill** (`workflow.auto_distill`): when enabled, `distill` runs automatically at the end of the wrap-up commands (`implement-tasks`, `commit-staged`, `pr`) via an embedded `## Automatic Distillation` section — non-blocking, never mutates SDD artifacts, and early-exits when there is nothing to capture. **Unlike `auto_next`, `auto_distill` defaults to ON (opt-out)** — only the literal `false` disables it.

**Configuration** (`.codexspec/config.yml`):

```yaml
workflow:
  auto_distill: true   # Default ON (opt-out). Only literal `false` disables.
```

Also togglable via `/codexspec:config` or `codexspec config --auto-distill on|off` (bare `--auto-distill` toggles).

**Implementation**: Edit `internal/command_templates/sources/distill.md` (then render it), `templates/commands/evolve.md`, and the embedded `## Automatic Distillation` sections in the wrap-up templates. The deterministic review runtime lives in `src/codexspec/distill_review/`; the `.claude/commands/codexspec/` and `.agents/skills/codexspec-*/` forms are regenerated from templates (do not hand-edit the derived copies).

### Systematic Debugging: debug

**Feature**: A root-cause-first debugging discipline, delivered from one definition two ways — as a standalone `/codexspec:debug` command and as a low-ceremony escalation that `implement-tasks` enters when a fix is not converging.

- **One discipline, two reach paths (DRY)**: the four-phase discipline (root-cause investigation hard gate → pattern analysis → single-hypothesis verification → failing-test-first fix; **≥3 failed fixes → stop and question the architecture**) lives once in `debug.md`. The standalone command *is* that file; the `implement-tasks` hook references it via `Invoke /codexspec:debug` and never duplicates the text.
- **Single hook, three trip conditions**: `implement-tasks` carries one `## Systematic Debugging Escalation` section that trips on (a) a stuck TDD green loop, (b) repairing a **non-trivial** functional/correctness defect surfaced by its `review-code` call, or (c) a verified finding whose `root_cause_class` recurs from an earlier review round, in which case `debug` treats the whole class as one defect (uniform fix plus a codebase-wide search). The escalation is conditional, non-gating, low-ceremony, and ends by explicitly resuming the task. `review-code` stays review-only and never references `debug`.
- **No config key, no artifact**: there is no `workflow.auto_debug` (systematic debugging when stuck is strictly-better default behavior, like conditional TDD); `debug` produces no persistent artifact — reusable root causes flow through the existing `distill` → `.codexspec/profile/pitfalls/` channel.

**Implementation**: Edit `templates/commands/debug.md` and the `## Systematic Debugging Escalation` section in `implement-tasks.md`; the `.claude/commands/codexspec/` and `.agents/skills/codexspec-*/` forms are regenerated from templates (do not hand-edit the derived copies).

### Review Convergence: incremental rounds and decision mode

**Feature**: Keep `review-code`'s complete-feature acceptance while removing redundant review work, so the `implement-tasks` final review loop converges. The gate is not weakened: every admitted P0–P3 finding still fails, and the final `PASS` always comes from one fresh complete review.

- **Incremental rounds**: `review-code --incremental-from <fingerprint>` re-reviews only the repair delta, the review partitions and contracts it touches (mapped through each inventory entry's `partition_ids`), and the carried-over follow-up obligations. Coverage of unchanged, unaffected entries is carried; the fresh reviewer never receives prior evidence, statuses, or findings, and carried coverage never suppresses a finding. `implement-tasks` runs complete → incremental after each green repair set → complete after an incremental `PASS`; only a complete `PASS` succeeds. There is no round cap.
- **Review state store**: records live outside the repository at `${XDG_CACHE_HOME:-~/.cache}/codexspec/review/<repo-id>/` (Windows: `%LOCALAPPDATA%\codexspec\review\<repo-id>\`). Reviews use `features/<full-feature-name>/` or `standalone/`, with one result per `rounds/<round-id>/` directory and `loop.json` for the feature loop. The fingerprint identifies content, so retries of unchanged content keep separate round IDs. See [Review storage and feature cleanup](#review-storage-and-feature-cleanup) for ownership checks and delivery evidence. Only the six-section report and the envelope go to the conversation.
- **Decision mode (`review.decided_by`)**: `reviewer` (default) keeps today's behavior. With `ask`, a finding whose trigger lies outside the project's real operating context becomes a pending scenario decision (a blocking gap, never `PASS`) instead of a failure; `implement-tasks` asks the user once and records the answer in `requirements.md` as a confirmed `OUT` (accept) or `CON` (fix) entry. Set it with `codexspec config --decided-by reviewer|ask` or `/codexspec:config`; `--decided-by` overrides one run. The coordinator strips `--decided-by` and `--incremental-from` before calling the resolver, which is unchanged.
- **Schema 3 envelope**: adds `review_scope`, `decided_by`, and `scenario_decisions`; `implement-tasks` and the eval harness accept only schema `3`.
- **Environment and isolation rules**: verification mirrors keep their own Git metadata and copied (not linked) dependencies and never share the original Git directory; the coordinator is the only spawner (depth 1); Codex reviewers use `spawn_agent` with `fork_turns: "none"` and Claude Code reviewers use a fresh non-fork subagent.

**Implementation**: Edit `internal/command_templates/sources/{review-code,implement-tasks,debug,config}.md`, render with `uv run python internal/command_template_fragments.py --write`, regenerate the tracked `.claude/commands/codexspec/` and `.agents/skills/` copies, and confirm `--check-distribution`. The `review-code` `argument-hint` is localized in `templates/translations/*.json`. The config helpers live in `src/codexspec/__init__.py` and write through the shared surgical writer `write_config_scalar` in `src/codexspec/worktrees.py` (also used by `workflow.worktrees`).

### Continuous Implementation Records

`implement-tasks` maintains feature-local `implementation.md` and `review-code.md`
as continuous human history, with current status at the top and linked implementation,
repair and review evidence. A new command invocation resumes unfinished work; it does
not reset human round IDs or replay completed tasks. Quick notes support resumption.
Before delivery the implementer reads both records in full, organizes them and
rechecks clarity, necessity and source fidelity.
Keep each formal human report once with unique facts and provenance. Validate both
machine results before separating them and keep the full JSON in the external store.
The implement-tasks source and both `templates/docs/` record templates define these rules.

Only the resolved feature's two actual process records are withheld from fresh
primary/specialist review input. `templates/review-code/change-review.md` defines
full-inventory accounting, the domain-separated non-record evidence projection and
no-leak search/diff/mirror handling. The implementation caller validates record
fidelity/links/completeness and checks the non-record state after publication.
Code PASS alone does not complete delivery or auto-dev; records must also be complete.
The resolver and schema-v3 envelope are unchanged. Regenerate host entries normally.

### Applicable Review Standards and Maintenance

The shipped `review-code` entry coordinates separately loaded runtime standards. Author shared/mode rules and checklists in `templates/review-code/`; `init` copies them to `.codexspec/review-code/` once for both hosts. The default gate and whole-code quality assessment share applicability and evidence discipline; their completion/reporting policies remain separate. The index stays lightweight, dimensions contain general checks, and each language/framework has one initial file with topic sections. Do not flatten these resources back into command fragments or split every topic into a file.

`workflow.auto_maintenance` defaults to `true` and is configured by `codexspec config --auto-maintenance on|off`, independently of stage advancement. Repair callers consume it; they do not expose another invocation flag. Substantiated current maintenance suggestions are always reported in a separate version-1 companion validated by `src/codexspec/review_maintenance.py`; version-3 defect findings remain mandatory. Enabled maintenance repairs need independently verified current benefit, compatible behavior, applicable checks, and bounded convergence. Disabled advice is reported without blocking the defect gate.

The development plugin bundle uses the repository root and explicitly selects public and compatibility command files under `.claude/commands/codexspec/`, so plugin-only reviewers can load `templates/review-code/` through host-resolved `${CLAUDE_PLUGIN_ROOT}` Markdown substitution. Publish the new tag before updating the marketplace root, component paths, ref and version together; until then, the published entry retains the preceding tag's root and component layout. See `docs/internal/repository-layout.md` for both layouts. The placeholder is not a Bash environment variable. Keep plugin command and resource paths inside the selected root.

### Codebase Onboarding: onboard

**Feature**: The **cold-start / bulk counterpart to `distill`** — a standalone `/codexspec:onboard [path]` command that scans an existing codebase once and batch-writes reusable knowledge into the shared `.codexspec/profile/` store, so a brownfield project's profile is grounded immediately instead of only after enough work has flowed through `distill`.

- **Reuses distill's store/format (DRY)**: onboard writes the same one-file-per-record, namespaced-id store; `distill.md` remains the canonical record-format doc (onboard adds only a cross-note there). onboard's deltas: `derivation` is always `inferred` → `status` is always `candidate` (never `vetted`), and `evidence.facts` holds a code observation (path + snippet) instead of a user quote.
- **Extracts only `conventions` + narrow `constraints`**; **never `decisions`/`pitfalls`** — a documented one is redundant to copy, an undocumented one is unreliable to infer (pitfalls are experiential; decision rationale would be fabricated); those two stay `distill`'s channels. Extraction is flexible agent judgment over what the code shows, not a fixed marker/file checklist; constraints come only from config-level explicit prohibitions with a precise evidence anchor (no signal → no constraint).
- **Tiered safety gate**: `conventions` are written immediately as `candidate` (take local effect, async-reviewable via `/distill review`); `constraints` (the one honored-first, highest-weight category) are held for a quick **persist / don't-persist** in-session review before writing — this gate is not `/distill review` and never promotes to `vetted`. The scan is high-signal-first, whole-repo, streaming/resumable, `.gitignore`-respecting (sensible fallback when no git), with optional `[path]` narrowing.
- **Standalone, additive, read-only on code**: not an SDD pipeline stage (no auto-next, no auto-hook, no Automatic Distillation section); read-only on the codebase, write-only to the profile; never clobbers existing `vetted`/human/`distill` records (append new files), so re-runs are idempotent.

**Implementation**: Edit `templates/commands/onboard.md` and the one-line onboard cross-note in `templates/commands/distill.md`; register `onboard` in `installer.py` under the `enhanced` category (adjacent to distill/evolve). The `.claude/commands/codexspec/` and `.agents/skills/codexspec-*/` forms are regenerated from templates (do not hand-edit the derived copies).

### Brownfield Reverse Specification: reverse-spec

**Feature**: The brownfield entry point and the anti-drift check — `/codexspec:reverse-spec [path]` reads existing code and either drafts SDD artifacts for it or reports how the code has diverged from its confirmed design.

- **Three modes, resolved before any output**: **overview** (no path — architectural survey producing a thin `design.md` plus `slices.md`, never a `spec.md` or `reconcile.md`), **generate** (path with no confirmed baseline — drafts `spec.md` + `design.md` scaled to complexity + a thin all-`open` `requirements.md` stub), **reconcile** (path with a confirmed baseline — writes `reconcile.md`). The lifecycle is generate → human confirmation → reconcile, repeatedly.
- **Two axes** (the load-bearing distinction): the **authority axis** (requirements > spec > design > plan > tasks) decides which artifact wins a conflict; the **reconcilability axis** (design ≳ spec ≫ requirements) decides what can be compared to code. Reconciliation therefore compares against **confirmed spec/design** and adjudicates direction with **requirements** — code is never mechanically compared to `requirements.md`, which deliberately withholds verifiable contracts.
- **Report, never repair** (opposite of `analyze`): when code and a confirmed spec disagree, the code may carry a defect or the spec may be stale, so the direction is surfaced (`fix-code` / `update-spec` / `needs-your-judgment`) but never applied. `analyze` may auto-remediate only because its fix direction is uniquely fixed by the authority hierarchy; here it is not. Three drift kinds (`undocumented-behavior`, `unimplemented-spec`, `semantic-mismatch`), severity assigned by **impact rather than by kind**, and `semantic-mismatch` requires evidence quoted from **both** sides.
- **Inference is never authority**: everything derived is marked `Status: inferred/open` and becomes a baseline only when the user flips it to `confirmed` and appends a Confirmation Log entry — reusing the `requirements.md` convention, adding no new command. An unconfirmed draft is refused as a baseline, since comparing code against a mirror of itself yields zero drift by construction.
- **Slice-sized and read-only**: the unit is a directory/module path; each generate run seeds `.codexspec/specs/<id>-<slice>/` whose `Slice:` header is the entire baseline-lookup mechanism (no index file). Artifact workspace creation **reuses the id/directory convention inside the routed output checkout**. Shared worktree routing may first prepare that checkout; artifact publication never switches or modifies the inspected source checkout. Standalone: no `auto_next`, no automatic hook, no Automatic Distillation section; never writes `.codexspec/profile/` (that store belongs to `distill`/`onboard`).

**Implementation**: Edit `templates/commands/reverse-spec.md`; register under the `enhanced` category in `installer.py`. The `.claude/commands/codexspec/` and `.agents/skills/codexspec-*/` forms are regenerated from templates (do not hand-edit the derived copies).

### Profile Consumption

**Feature**: Make a project's distilled `.codexspec/profile/` **take effect locally** — the read side that complements `distill` (which writes) and `evolve` (which contributes upstream). Without it the profile was write-only-then-upstream; this closes the loop so accumulated knowledge stops repeated pitfalls and re-litigated decisions **within the user's own project**.

- **Two consumption layers**:
  - **Ambient (A)** — `codexspec init` injects a bounded, idempotent managed block (`<!-- CODEXSPEC PROFILE START/END -->`) into each configured integration's context file (**CLAUDE.md and/or AGENTS.md** per `project.ai`), so the profile is discoverable in every session including plain chat.
  - **Requirements-time (B)** — `specify` reads the profile during discovery (a `## Consult Project Profile` step), so `requirements.md` is a synthesis that already accounts for it. **Only `specify` reads the profile**; downstream stages keep `requirements.md` as authority (transitive), and `review-code`/`evolve`/the constitution are untouched.
- **Uniform pointer block (identical on both channels, no `@import`)**: CLAUDE.md and AGENTS.md get the **same** block — constraints as a strong mandatory pointer ("before non-trivial work you MUST read every record under `.codexspec/profile/constraints/`"), and `conventions`/`pitfalls`/`decisions`/`strategies`/`runbooks` as a pointer index read on demand (the block also directs active recall and near-moment `distill` capture). No `@import` anywhere, so the block is channel-neutral, the always-loaded footprint is independent of profile size, and there is no inlined copy to go stale. Accepted trade-off: constraints are no longer guaranteed in-context (a strong pointer, not `@import`), in exchange for channel uniformity and a conflict-free store.
- **One-file-per-record store (conflict-free parallel merges)**: the store is `.codexspec/profile/{constraints,conventions,pitfalls,decisions,strategies,runbooks}/`, **one record per file** (`<id>.md`, or `<id>-<slug>.md` — the id stays the filename's unique prefix and a semantic slug is appended for readability; the id, heading, and `[[id]]` links are unchanged). Parallel feature branches add differently-named files, so distilled knowledge merges with **zero conflict** — no manual merge is ever imposed on the user. distill's add/replace/remove become create/edit/delete of a single file.
- **Immediate effect, no re-init**: init **unconditionally** injects the block and **ensures the profile scaffold** (the six category directories, each kept by a `.gitkeep`), so knowledge distilled later is live at once with no dangling reference. No `status` filter for local use — `candidate` records take effect locally (weighted with caution); `vetted` remains only the `evolve` gate.

**Implementation**: `src/codexspec/profile.py` (`ensure_profile_scaffold` / `render_profile_block` / `inject_profile_block`), wired into `src/codexspec/__init__.py` (scaffold + CLAUDE.md injection, after the compliance import) and `src/codexspec/integrations/codex.py` (AGENTS.md injection); the store layout + B-layer read live in `templates/commands/distill.md` and `templates/commands/specify.md`. CodexSpec's own repo receives the ambient block by dogfooding `init` at release (not by hand-editing its CLAUDE.md/AGENTS.md); the `.claude/commands/` and `.agents/skills/` forms of `specify` regenerate from the template.

### Shared Blueprint and Autonomous Development: blueprint / auto-dev

**Feature**: A shared product blueprint plus an autonomous development loop over it. `/codexspec:blueprint` discusses and maintains confirmed requirements in a single shared document; `/codexspec:auto-dev` takes ownership of a dedicated workspace and develops every pending requirement in that blueprint end-to-end through the existing SDD chain.

- **Shared blueprint document**: `.codexspec/blueprint.md` in a dedicated Git worktree on a fixed branch (`codexspec/auto-dev`, worktree `<repo>-codexspec-worktrees/worktree-for-codexspec-auto-dev`), so multiple feature branches share one confirmed-requirements source.
- **Strict mutation protocol**: the blueprint changes only through a versioned JSON request/response protocol (`append_requirement`, `replace_pending_requirement`, `delete_pending_requirement`, `move_pending_requirement`, `update_status`) classified strictly as `invalid_request → conflict → rejected → applied`, with exact-byte SHA-256 optimistic concurrency (`expected_blueprint_hash`).
- **Managed metadata**: each block carries an exact three-line managed prefix (Feature ID / Development Status / Feature Directory); pending blocks are freely editable, in-progress/completed blocks are view-only, and only `auto-dev` may transition status (with a valid ownership token).
- **Atomic persistence**: every applied operation is one atomic file replacement plus one blueprint-only commit, journaled with a recovery record so every interrupt window recovers deterministically or fails closed.
- **Renewable ownership**: `auto-dev` holds a random fencing token with heartbeat renewal; stale runs are reclaimed automatically and the old token fails closed (`lost_ownership`). Synchronization merges are fenced by a merge-owner record and can only end as verified-merged or aborted at the pre-merge HEAD.
- **Run-local delegation**: under auto-dev, each SDD stage skips only its Auto-Next section (keyed on an invocation-context marker) and returns its result to the run; direct invocations keep existing `workflow.auto_next` behavior.
- **Public CLI**: `codexspec show-blueprint` prints the blueprint byte-for-byte (translated diagnostics on failure, read-only); `_blueprint-helper` and `_auto-dev-helper` are hidden machine surfaces, not documented commands.

**Implementation**: `src/codexspec/blueprint.py` (pure document model + protocol), `src/codexspec/automation.py` (Git runner, worktree/branch substrate, blueprint store, ownership, sync/commits), CLI wiring in `src/codexspec/__init__.py`, registration in `src/codexspec/commands/installer.py`, templates `templates/commands/blueprint.md` / `auto-dev.md` plus delegation sections in the five stage templates. The `.claude/commands/codexspec/` and `.agents/skills/codexspec-*/` forms are regenerated from templates (do not hand-edit the derived copies).

### Plugin Marketplace Support

**Feature**: CodexSpec is available as a Claude Code plugin via the plugin marketplace.

**Purpose**: Allow users to install CodexSpec slash commands directly without the CLI tool.

**Marketplace Configuration**:

The maintained configuration is [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json).
Its CodexSpec entry selects the published tag, explicitly lists public and compatibility
command files, and declares the bundled hook path. Use that file as the configuration
source; the release procedure verifies its paths against the selected tag.

**Key Design Decisions**:

1. **Single Plugin Package**: All CodexSpec commands bundled as one plugin (not separate plugins per command)
2. **`strict: false`**: Plugin doesn't require `plugin.json` - commands work directly from markdown templates
3. **Version Sync**: `codexspec:release` updates marketplace ref/version through commit-staged after the verified tag exists.
4. **Multi-language Support**: Reuses existing LLM dynamic translation via `.codexspec/config.yml`

**Installation Methods Comparison**:

| Method | Best For | Features |
|--------|----------|----------|
| CLI (`uv tool install`) | Full development workflow | `init`, `check`, `config` commands + slash commands |
| Plugin Marketplace | Quick start, existing projects | Slash commands only |

**Publish Integration**:

- `codexspec:release` follows `internal/references/release.md` for the complete procedure.
- `publish.sh` checks versions/distribution, builds, uploads, verifies hashes and tags.
- Marketplace commands are an explicit public/compatibility file list; internal
  maintenance commands are excluded and the distribution gate verifies that boundary.

**User Installation**:

```bash
# Add marketplace
> /plugin marketplace add Zts0hg/codexspec

# Install plugin
> /plugin install codexspec@codexspec-market
```

## Available Slash Commands

### Configuration

| Command | Description |
| --- | --- |
| `/codexspec:config` | Inspect and update project settings |

### Core Commands (13)

| Command                      | Description                              |
| ---------------------------- | ---------------------------------------- |
| `/codexspec:constitution`    | Create/update project constitution       |
| `/codexspec:specify`         | Create feature specification             |
| `/codexspec:blueprint`       | Discuss and maintain confirmed requirements in the shared product blueprint |
| `/codexspec:generate-spec`   | Generate detailed spec from requirements |
| `/codexspec:spec-to-design`  | Produce design.md (architecture/components/ADR-lite) from spec |
| `/codexspec:design-to-plan`    | Convert design to implementation plan    |
| `/codexspec:plan-to-tasks`   | Break down plan into tasks               |
| `/codexspec:review-spec`     | Review specification                     |
| `/codexspec:review-design`   | Review design                            |
| `/codexspec:review-plan`     | Review technical plan                    |
| `/codexspec:review-tasks`    | Review task breakdown                    |
| `/codexspec:implement-tasks` | Execute implementation                   |
| `/codexspec:auto-dev`        | Autonomously develop every pending requirement in the shared blueprint |

### Enhanced Commands (6) - NEW

| Command                      | Description                                 |
| ---------------------------- | ------------------------------------------- |
| `/codexspec:clarify`         | Ask clarification questions before planning |
| `/codexspec:analyze`         | Cross-artifact consistency analysis with auto-remediation |
| `/codexspec:checklist`       | Generate requirements quality checklists    |
| `/codexspec:tasks-to-issues` | Convert tasks to GitHub issues              |
| `/codexspec:debug`           | Systematic root-cause debugging (standalone + implement-tasks escalation) |
| `/codexspec:reverse-spec`    | Brownfield: reverse-derive spec/design from code, then reconcile code against the confirmed baseline |

### Self-Evolution Commands (3) - NEW

| Command                | Description                                                              |
| ---------------------- | ------------------------------------------------------------------------ |
| `/codexspec:distill`   | Distill reusable cross-feature knowledge from an interaction into `.codexspec/profile/` |
| `/codexspec:evolve`    | Compile vetted profile knowledge into a command/skill draft and contribute it upstream via a reviewed PR |
| `/codexspec:onboard`   | Cold-start the project profile from an existing codebase (distill's bulk counterpart): scan → conventions + narrow constraints, never decisions/pitfalls |

### Internal Maintenance Commands (NOT distributed to users)

The maintenance tools are repository-only Claude commands
and native Codex skills. They serve root README synchronization, the existing
docs/en site workflow, multilingual README workflow diagrams and project releases. They are not installed into
user projects by codexspec init, and remain outside the 28 distributed commands.

| Operation | Claude Code | Codex |
|-----------|-------------|-------|
| Translate README/site docs | `/codexspec:translate-docs` | `$codexspec:translate-docs` |
| Check translation fidelity | `/codexspec:check-i18n-semantics` | `$codexspec:check-i18n-semantics` |
| Update workflow diagrams | `/codexspec:update-workflow-diagrams` | `$codexspec:update-workflow-diagrams` |
| Release CodexSpec | `/codexspec:release` | `$codexspec:release` |

Use --readme --lang all for the seven root README variants. Default site mode
remains docs/en with docs/zh, ja, ko, es, fr, de and pt-BR destinations. Shared
selection, translation, navigation and semantic rules live in
internal/references/doc-translation.md.

Diagram updates use internal/workflow_diagrams/README.md as their single update
procedure, including source selection, translation review, regeneration, rendered
inspection and recovery. They retain eight languages and both themes.

Release maintenance follows internal/references/release.md, including the current
major/minor patch increment, guarded commits, exact-commit CI and state-based recovery.

Authored entry sources are the four .claude/commands/codexspec/ Markdown files.
Generate their native .agents/skills/codexspec-*/SKILL.md counterparts with
python -m internal.maintainer_doc_skills --write; check with --check.
The existing --check-distribution gate also compares these exact derived entries.
Never hand-edit generated Codex copies or add these commands to public templates.
Current sessions must load the selected checkout's actual command/skill files.

### Git Workflow Commands

| Command                    | Description                                         |
| -------------------------- | --------------------------------------------------- |
| `/codexspec:commit-staged` | Generate commit from staged changes strictly from the staged diff |
| `/codexspec:pr`            | Generate PR/MR descriptions                         |
| `/codexspec:cleanup` | Review and approve local cleanup of review caches, worktrees and branches after delivery |
| `/codexspec:release-notes` | Draft release notes for a project |

### Code Review Commands (1)

| Command                      | Description                                      |
| ---------------------------- | ------------------------------------------------ |
| `/codexspec:review-code` | Review code in any language for idiomatic clarity, correctness, robustness, architecture, and constitution alignment |

## Development Guidelines

### Code Style

- **Line Length**: 120 characters max
- **Formatting**: Follow PEP 8
- **Imports**: Use absolute imports
- **Type Hints**: Use type hints for public functions
- **Docstrings**: Use docstrings for public functions and classes

### Naming Conventions

- **CLI Commands**: lowercase with hyphens (e.g., `design-to-plan`)
- **Python Functions**: snake_case (e.g., `get_templates_dir`)
- **Python Classes**: PascalCase (e.g., `Console`)
- **Constants**: UPPER_SNAKE_CASE (e.g., `__version__`)

### Error Handling

- Use Typer's `Exit` for CLI errors
- Provide clear, actionable error messages
- Use Rich for formatted output

### Testing

- Write tests for all public functions
- Use pytest fixtures for common setup
- Test edge cases and error conditions

### Script Testing

Scripts are tested via pytest subprocess calls:

- **Bash scripts**: `tests/scripts/bash/`
- **PowerShell scripts**: `tests/scripts/powershell/`

Run script tests:

```bash
# All script tests
uv run pytest tests/scripts/ -v

# Bash only
uv run pytest tests/scripts/bash/ -v

# PowerShell only (requires pwsh installed)
uv run pytest tests/scripts/powershell/ -v
```

**Prerequisites for PowerShell tests:**

- Install PowerShell: https://learn.microsoft.com/powershell/
- Tests are automatically skipped if pwsh is not available

## Commands Implementation Status

| Command                      | Status     | Notes                                                                         |
| ---------------------------- | ---------- | ----------------------------------------------------------------------------- |
| `init`                       | ✅ Complete | Initializes project structure, supports --lang, Constitution Compliance check |
| `check`                      | ✅ Complete | Checks for installed tools                                                    |
| `version`                    | ✅ Complete | Displays version info                                                         |
| `config`                     | ✅ Complete | View/modify project configuration                                             |

The [public command list](#available-slash-commands) covers all 28 distributed
templates. The [internal maintenance commands](#internal-maintenance-commands-not-distributed-to-users)
are available only in this repository. For instructions on updating the installed
copies, see [Self-Bootstrap](#self-bootstrap-never-edit-claudecommandscodexspec-directly).

### Constitution Compliance Feature

The `init` and `/codexspec:constitution` commands now include a **dual safeguard mechanism** to ensure CLAUDE.md contains the Constitution Compliance section:

- **init command**: Checks existing CLAUDE.md for compliance section; prompts user to add if missing
- **constitution command**: On first-time creation, checks CLAUDE.md and offers to prepend compliance section

**Helper Functions** (in `src/codexspec/__init__.py`):

- `has_compliance_section(Path) -> bool`: Check if CLAUDE.md has compliance section
- `prepend_compliance_section(Path) -> None`: Prepend compliance section to existing CLAUDE.md
- `confirm_add_compliance() -> bool`: User confirmation prompt
- `_get_compliance_section_content() -> str`: Get compliance section content

## Extension System

CodexSpec supports a plugin architecture for custom commands.

### Extension Structure

```
my-extension/
├── extension.yml          # Manifest
├── commands/              # Custom commands
└── README.md
```

### Extension Manifest

```yaml
schema_version: "1.0"

extension:
  id: "my-extension"
  name: "My Extension"
  version: "1.0.0"
  description: "What it does"

requires:
  codexspec_version: ">=0.1.0"

provides:
  commands:
    - name: "codexspec.my-extension.command"
      file: "commands/command.md"
      description: "Description"
```

See `extensions/EXTENSION-DEVELOPMENT-GUIDE.md` for details.

## Future Development Reference

### Multi-AI Agent Support (Not Yet Implemented)

Spec-kit supports 15+ AI agents. CodexSpec currently focuses on Claude Code but could be extended to support:

| Agent              | Notes                      |
| ------------------ | -------------------------- |
| Gemini CLI         | Google's AI assistant      |
| GitHub Copilot     | VS Code integration        |
| Cursor             | AI-powered IDE             |
| Windsurf           | Codeium's IDE              |
| Codex CLI          | OpenAI's CLI               |
| Amazon Q Developer | AWS AI assistant           |
| Others             | See spec-kit for full list |

**Implementation Considerations:**

1. Different command directory structures:
   - Claude: `.claude/commands/`
   - Gemini: `.gemini/commands/`
   - Copilot: `.github/agents/`
2. Different command formats:
   - Most use Markdown with YAML frontmatter
   - Some use TOML or other formats
3. Different argument handling
4. Agent-specific features and limitations

**Reference:** See `spec-kit/` directory for implementation details.

### Other Future Enhancements

1. **Interactive Mode**: Guided workflow with prompts
2. **Validation Framework**: Automated validation of artifacts
3. **Template Customization**: User-defined templates
4. **Extension CLI Commands**: `codexspec extension list/add/remove`
5. **Web UI**: Browser-based workflow management

## Key Implementation Details

### UV Tool Installation

The project is designed to work with `uv tool install`:

```bash
uv tool install codexspec --from git+https://github.com/Zts0hg/codexspec:git
```

This requires:

1. Proper `pyproject.toml` configuration
2. Entry point in `[project.scripts]`
3. Correct package structure

### Template Directory Resolution

Templates must be found both in development and when installed:

```python
def get_templates_dir() -> Path:
    # When installed via uv/pip
    package_dir = Path(__file__).parent.parent.parent / "templates"
    if package_dir.exists():
        return package_dir
    # Fallback
    return Path(__file__).parent.parent / "templates"
```

### Cross-Platform Compatibility

- Use `pathlib` for all path operations
- Handle Windows vs Unix command differences
- Support both Bash and PowerShell scripts

## When Working on This Project

### Self-Bootstrap: Never Edit `.claude/commands/codexspec/` Directly

**CRITICAL**: CodexSpec uses itself. The directory `.claude/commands/codexspec/` in this repository is an **install artifact** — it is the output of running `codexspec init` (or equivalent) on the CodexSpec project itself, not a source of truth.

**Rule**:

- ❌ **Never manually edit** files under `.claude/commands/codexspec/` for distributed commands. Any change there will be silently overwritten the next time CodexSpec is reinstalled, and will never reach end users.
- ✅ **Always edit** the authoritative maintainer source instead. For a command with `internal/command_templates/sources/<command>.md`, edit that file and/or its fragments, then run the renderer in write mode. For any other command, edit `templates/commands/<command>.md` directly. The propagation path is:
  1. Edit the authoritative source; for an opted-in command run `uv run python internal/command_template_fragments.py --write`
  2. Publish a new CodexSpec version with `codexspec:release`
  3. Re-run `codexspec init` (or `uv tool install --force .`) to sync `.claude/commands/codexspec/` from the updated templates

**The authored exceptions** are translate-docs, check-i18n-semantics,
update-workflow-diagrams and release in
.claude/commands/codexspec/. Their shared instructions are internal, and their
Codex entries are derived by internal.maintainer_doc_skills. They have no public
templates counterpart. Fragment synchronization preserves these authored files;
distribution checks validate their native counterparts. The pre-existing
review-python-code.md and review-react-code.md compatibility artifacts likewise
remain outside fragment rewriting. See the project constitution's internal
maintenance exception for the authoring and verification rules.

**When auditing or analyzing the project**: treat `.claude/commands/codexspec/<distributed-command>.md` as a derived file, the same way you would treat a compiled artifact or a lockfile — read it to observe the installed state, but make fixes upstream in `templates/commands/`.

### Two Constitutions, Two Different Purposes — Do Not Confuse Them

There are **two** constitution-related artifacts in this repo. They serve **completely different audiences** and must **never** be treated as copies of each other.

| Artifact | Audience | Purpose |
|---|---|---|
| `.codexspec/memory/constitution.md` (tracked) | **CodexSpec project developers** (you, future contributors) | Governance for this specific repository. Contains CodexSpec-project-specific rules like the Slash Command Template Modification Rules and the Self-bootstrap rule. |
| `_get_default_constitution()` in `src/codexspec/__init__.py` (hardcoded string, L1489-1556) | **End users of CodexSpec** | The **generic baseline** that `codexspec init` writes into a user's brand-new project. Users then customize it for their own project via `/codexspec:constitution`. |

**These are not mirrors of each other.** They are independent documents that happen to share a name ("constitution"):

- ❌ Do **not** "sync" edits between them. A CodexSpec-project-specific rule (e.g. Self-bootstrap, template modification workflow) has no meaning for end users and should stay out of `_get_default_constitution()`.
- ❌ Do **not** treat `.codexspec/memory/constitution.md` as a "reference" or "template" for the default. It is governance for the project you are working on right now, nothing more.
- ❌ Do **not** treat `_get_default_constitution()` as the source of truth for this project's principles. This project's principles live in the tracked `.codexspec/memory/constitution.md`.
- ✅ **Decision rule**: "Is this rule about how to develop CodexSpec itself, or is it a generic principle every CodexSpec end user would want?" Former → `.codexspec/memory/constitution.md`. Latter → `_get_default_constitution()`. Most rules belong in exactly one of the two, never both.

This distinction is also recorded at the top of `.codexspec/memory/constitution.md` as a "SCOPE" callout — if you ever find yourself tempted to "propagate" a change between the two, re-read that callout first.

### Before Making Changes

1. Read this CLAUDE.md file
2. Understand the current implementation status
3. Check existing code for patterns to follow
4. Ensure changes align with project goals

### When Adding Features

1. Update this CLAUDE.md if architecture changes
2. Add tests for new functionality
3. Update README.md for user-facing changes
4. Follow existing code patterns

### When Fixing Bugs

1. Write a test that reproduces the bug
2. Fix the bug
3. Ensure all tests pass
4. Update documentation if needed

## Quick Reference

### Common Commands

```bash
# Install for development
uv sync --dev

# Run CLI locally
uv run codexspec --help

# Run tests
uv run pytest

# Lint code
uv run ruff check src/

# Build package
uv build

# Install locally for testing
uv tool install --force .
```

### Important Files

| File                        | Purpose                                           |
| --------------------------- | ------------------------------------------------- |
| `pyproject.toml`            | Project configuration, dependencies, entry points |
| `src/codexspec/__init__.py` | Main CLI implementation                           |
| `src/codexspec/i18n.py`     | Internationalization utilities                    |
| `templates/commands/*.md`   | Complete slash-command distribution templates; direct source unless the command is opted into internal fragments |
| `internal/command_templates/` | Optional maintainer sources and literal fragments; never shipped |
| `internal/command_template_fragments.py` | Maintainer renderer and read-only distribution check |
| `scripts/bash/*.sh`         | Bash helper scripts                               |
| `scripts/powershell/*.ps1`  | PowerShell helper scripts                         |
| `extensions/`               | Extension system                                  |
| `README.md`                 | User documentation                                |
| `CLAUDE.md`                 | This file - AI development context                |

---

*This file is the source of truth for AI assistants working on CodexSpec. Keep it updated as the project evolves.*

<!-- CODEXSPEC PROFILE START -->
## CodexSpec Project Profile

**Project constraints (highest priority — read these FIRST):** before any non-trivial work you MUST read every record under `.codexspec/profile/constraints/` — the project's hard prohibitions (严禁 / 仅允许). Honor them before anything else.

**Actively recall relevant knowledge before non-trivial work.** Do not wait to stumble on it: scan the record headings and their `scope/when` (and, for strategies, `trigger`) lines across the categories below, and read every record whose condition matches the task you are about to start (each directory holds one record per file):

- `.codexspec/profile/conventions/` — cross-feature conventions / steering; read before adopting a pattern, structure, or naming choice.
- `.codexspec/profile/pitfalls/` — known traps and their workarounds; read before implementing or debugging in an area that may have bitten before.
- `.codexspec/profile/decisions/` — past cross-feature / architectural decisions; read before deciding in the same area, to reuse prior rationale rather than re-litigate it.
- `.codexspec/profile/strategies/` — metacognitive trigger→action rules (and `scope: self` notes on the agent's own recurring slips); read before choosing an approach or when a fix is not converging.
- `.codexspec/profile/runbooks/` — ordered multi-step procedures with failure recovery; read before carrying out a known multi-step task.

Read the full record — each carries a `status` of `candidate` or `vetted`; weight `candidate` items with appropriate caution. A directory may be empty until `/codexspec:distill` has captured knowledge.

**Capture knowledge as you go.** When this session produces reusable cross-feature knowledge — even in plain chat or a non-SDD fix — run `/codexspec:distill` near that moment rather than only at wrap-up. Pass CODEXSPEC_DISTILL_ORIGIN: automatic and CODEXSPEC_DISTILL_WORKSPACE: <selected absolute workspace> as invocation context. Each actual automatic capture delta gets a separate local commit under distill's bounded recovery rules; manual distill leaves submission to the user. It is non-blocking and early-exits when there is nothing new.
<!-- CODEXSPEC PROFILE END -->

### Ordinary Feature Worktrees

`workflow.worktrees` defaults on; only literal `false` selects in-place ordinary writes.
`src/codexspec/worktrees.py` owns checkout-local YAML access, feature/maintenance creation,
Git registration validation, durable preparation state, and the verification handoff.
The hidden `_worktree-helper` exposes absolute JSON paths for scripts and agents.
All 28 command sources include `workspace-routing.md`; regenerate their distributed
and installed forms when changing this contract.

Use `<primary-repository>-codexspec-worktrees/<full-feature-id-and-name>` for ordinary
features, and fixed basenames for maintenance and auto-dev. Discovery handles normal
and bare repositories independently of the invoking linked checkout. Baselines compare
local/remote main by ancestry after fetch; divergent histories merge in the new checkout
and remain non-ready until verified. Preparation metadata is stored under the common
Git directory, protected by a short creation lock. Never replace missing/occupied paths
with main-checkout writes. Keep prepared worktrees after completion.

### Review storage and feature cleanup

The `review-lifetime.md` fragment binds each complete, incremental or audit
round to a separate temporary area. The caller owns workflow handoff. Direct
reviews own their delivery checks. Callers pass `"uses":[]`. Keep evidence
outside disposable `work/`.
For each defect review save `producer.json` next to the report before the
outer coordinator calls `bind-result`. Record `producer_version` there and
in the workflow's `loop.json` using the active installation or plugin version.
Reuse only compatible rounds of the same feature. Check the round ID and
fingerprint. On an ambiguous match or a missing, inconsistent or changed
version, recheck outstanding work from code and formal documents and run
a fresh complete review. Only exclusive work whose consumers have finished
and whose evidence has been accepted can be released automatically.

`/codexspec:cleanup` starts with a read-only inventory grouped by feature.
Use `--feature` with an exact full name, `--cache` for reviews or `--branches`
for local Git work and workspace records. Check whether the current feature
commit was merged. For a squash or rebase compare actual changes and
later commits. A default branch rollback cannot undo a merge. New feature
commits need new evidence. When evidence is insufficient the user may
explicitly confirm the merge of that exact version. Removal approval is
separate. Integrated records can establish delivery after retirement.

Recommend all verified delivered ordinary features. One approval can cover
all or a subset. A feature's entire `features/<full-feature-name>/` directory
is one selection, including incomplete rounds and the ledger. The Git common
directory path and exact feature name define manual cache scope even after
a new clone at the same path. Never infer permission to reuse results from
this selection. Preserve formal records and explain when removing evidence requires a fresh review.
List standalone reviews separately without a feature filter. Offer only
completed idle reviews for explicit selection.

Before worktree removal, account for all changes, including ignored files.
Resolve conflicts first. Verify transfers to the default checkout, preserve
ignore status and leave decisions on uncertain material to the user.
A requested commit uses a separate branch, project checks, verified merge
and cleanup of that branch. Keep undelivered work and unrelated staging.
`src/codexspec/cleanup_runtime.py` binds each removal to a fresh observation.
The helper blocks direct dependencies. For complex configuration, verify
every reported dependency in the affected checkout using read-only Git
offline. Keep the affected item if still needed or uncertain.
Reinspect and report actual outcomes, destinations and remaining work.
Keep the published plugin menu tied to its tag. Check upcoming commands and
helper bytes separately through the distribution gate.

Configuration and mutable profile-review setup route before writing. Config values stay
checkout-local; destination values govern toggles, and Git integration propagates edits.
First-time and update init are explicit routing exceptions. Auto-dev always keeps its
fixed workspace and existing ownership protocol, even when ordinary isolation is off.

## Unified Staged Commit Analysis

The managed commit guidance block is installed into both integration context files
by src/codexspec/commit_guidance.py. It routes authorized agent commits through
commit-staged, including plain conversation and SDD workflows.

src/codexspec/staged_commits.py prepares helper-owned Git indexes without changing
caller staging and guards commits against stale analyzed content. Agents perform
semantic analysis through commit-staged preview; Python helpers do not call an
LLM. Full messages, including bodies, cross the hidden helper interfaces.

Auto-dev uses prepare-feature then commit-feature. Blueprint uses prepare then
apply, preserving the existing journal only around final publication/commit.
Preparations live under the Git coordination directory and reserve generated
feature IDs. Finalization validates ownership, HEAD, tree and current proposed
content. Original Git hooks are delegated, and hook-induced staged changes abort
for new preparation and analysis. Do not restore the legacy fixed-message path.

<!-- CODEXSPEC COMMITS START -->
## Commit Messages

Before creating an authorized Git commit, invoke `/codexspec:commit-staged` to analyze staged
changes and generate the message. This applies in plain conversation and SDD
workflows, including auto-dev feature commits and blueprint commits. Command
availability alone is not an invocation.

The calling workflow prepares staging. `commit-staged` must not choose or stage
files, and must not describe unstaged changes or conversation-only intent. Use a
body when needed to cover material staged changes accurately and completely.

For helper-owned commits, prepare the helper's explicit index first, invoke
`/codexspec:commit-staged -p` against that index, and pass the full message and analyzed tree
to the helper's finalization action. Keep ownership, path, locking, and recovery
checks. If content changes, prepare and analyze again before committing; never
fall back to a fixed message or direct Git execution to bypass a failed check.
This rule does not grant authorization to stage, commit, or push.
<!-- CODEXSPEC COMMITS END -->

<!-- CODEXSPEC SPECS START -->
## CodexSpec Historical Specs

Before substantive requirements, behavior, design, implementation, debugging, or
review judgments, actively recall relevant history under `.codexspec/specs/`.
This applies in ordinary conversation and SDD workflows. Prepare background before
questioning the user. Purely mechanical edits, such as spelling or formatting
with no substantive judgment, may omit recall.

Select related features by the task's capabilities, affected modules, interfaces,
and terminology; use directory names, artifact headings, and targeted text search
to find candidates. Read relevant requirements and follow earlier and later
additions, changes, and references. Do not stop at the first matching document or
load every historical artifact. Use feature-directory timestamps to reconstruct
the iteration timeline, together with explicit confirmation and replacement
records, including later revisions inside an older feature directory.

Confirmed content in each `requirements.md` is an authoritative user decision
record. Older unchanged requirements remain applicable; an unrelated later feature
does not replace them. Combine later additions with earlier requirements. A later
explicit change updates the same matter while retaining the earlier rationale
and unrelated requirements. Open proposals are not confirmed decisions. When a
relationship is unclear, explain the specific difference and ask a concise
question; do not assume an earlier requirement expired.

The user's latest explicit decision in the current interaction takes precedence
over historical specs: history must never override or replace it. Explain relevant
changes and implications. Do not ask again about the same explicit decision merely
because history differs. Use the owning requirements workflow to reflect changed
requirements before downstream artifacts rely on them, without repeating an
already answered question. Historical background must not silently rewrite current
requirements or broaden the selected target, permissions, or staged-only inputs.

Read to the depth needed for the scenario:

- Requirements discussion (including specify and blueprint): reconstruct the
  requirements timeline; read design rationale when needed to explain a trade-off.
  Prepare known background, applicable requirements, and differences to confirm.
- Design and planning: use confirmed requirements plus relevant historical designs,
  alternatives, and trade-offs; consult plans when implementation experience matters.
- Implementation and debugging: establish expected behavior and its successive
  changes, then examine relevant design, code and tests; plans alone do not prove implementation.
- Code review: trace concrete changes and concerns to relevant requirements and
  designs, checking current requirements, compatibility, and repeated problems.

Reuse applicable established information instead of asking the user to reconstruct
it. If continued applicability needs confirmation, present the known background
and a short targeted question. If history is missing or incomplete, distinguish
what is known from what remains uncertain; never invent decisions or confirmation.
For legacy artifacts without requirements, use available evidence and disclose
that original user confirmation cannot be established from those artifacts alone.

Stop expanding retrieval when relevant requirements, decision evolution, and
applicability support the current judgment. Do not expand into unrelated history;
ask about any remaining material ambiguity instead of silently choosing an answer.
Reuse prepared background across workflow stages and duplicate entry points.
Supplement retrieval when scope changes, new evidence appears, or the background
is insufficient for the judgment required. Reuse never makes incomplete evidence
sufficient. Keep relevant source paths and decision relationships with the prepared
background so later stages can reuse it without reconstructing the entire history.
<!-- CODEXSPEC SPECS END -->

## Project installation inventory and upgrade

`src/codexspec/installations/` owns offline discovery, installation metadata, target
release acquisition, temporary rendering, Git preflight and checked application.
`scan` delegates from the CLI entry point; `init` publishes metadata only after
comparing installed output with the shared release renderer. Metadata uses a
versioned UTF-8/LF projection and hashes only managed context blocks.

The private `python -m codexspec.installations.worker` protocol renders in temporary
output using the target release's own installers. It receives no writable user-project
destination. The calling CLI validates paths, preserves project settings, checks
affected Git blobs (including hidden index-flag edits), and publishes metadata last.
Do not add backup, Git mutation, global CLI replacement or safety-bypass behavior.
Keep one-step upgrades for previous callers. They can replace a clean, committed
customization at a new cleanup path. The current planner also checks ownership.
The [CLI guide](docs/en/reference/cli.md#upgrade-and-refresh-a-project) lists
the exact paths. Focused regressions live in `tests/test_installation_*.py`,
`tests/test_scan_cli.py` and `tests/test_cleanup_workflow.py`.
