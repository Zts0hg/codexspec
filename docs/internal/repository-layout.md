# Repository Layout & Audience Separation

> ⚠️ **SCOPE**: This document governs the **CodexSpec repository layout** — how the repo's top-level paths are organized, and which of them ship to end users vs. are maintainer-internal. Read it **before** adding, moving, or deleting files, or changing packaging. It is imported into `CLAUDE.md` via `@`.

## Core Principle

CodexSpec is a tool that end users **install** (`uv tool install` / Claude Code plugin marketplace). Therefore every top-level path belongs to exactly one of two audiences:

- **USER-facing** — reaches users: appears in the wheel/sdist, and/or is copied into a user's project by `codexspec init`.
- **MAINTAINER-internal** — used only to develop, test, publish, or operate CodexSpec itself. **Never** reaches end users.

Keeping the two physically separated — and enforcing the boundary via explicit packaging config — is what prevents leaks of maintainer tooling, **secrets**, and internal assets into user packages. This is a deliberate, load-bearing design, not an accident.

## Top-level Path Classification

| Path | Audience | In wheel/sdist? | Copied by `init`? | Notes |
|---|---|---|---|---|
| `src/codexspec/` | USER | wheel (=the package) + sdist | commit and cleanup runtimes | CLI implementation and two standalone helpers |
| `templates/` | USER | wheel + sdist | yes (commands/docs/review resources) | Complete slash-command distribution templates; direct source for commands not opted into maintainer fragments |
| `templates/review-code/` | USER | wheel + sdist | yes (shared by both hosts) | Runtime index, common/mode rules, and conditional checklists; authored here |
| `.codexspec/review-code/` | **derived** | — | — | Installed review resources; update shipped files upstream |
| `scripts/bash/*.sh` | USER | wheel + sdist | yes (mac/linux) | The ONLY scripts `init` copies on unix |
| `scripts/powershell/*.ps1` | USER | wheel + sdist | yes (windows) | The ONLY scripts `init` copies on windows |
| `scripts/python/` | **MAINTAINER** | ❌ excluded | ❌ | Claude Code automation; contains `.env` (secrets), `.venv/`, `logs/` |
| `internal/` | **MAINTAINER** | ❌ (outside every include) | ❌ | Maintainer ops and authoring tools, including optional command-fragment sources; never user runtime content |
| `docs/` | MAINTAINER (site build source) | ❌ | ❌ | mkdocs `docs_dir`; builds the Pages site — **not** a docs store |
| `docs/internal/` | MAINTAINER | ❌ (site + pkg) | ❌ | internal reference assets; listed in mkdocs `exclude_docs` |
| `.codexspec/memory/` | MAINTAINER | ❌ | ❌ | repo governance (`constitution.md`, this file) |
| `.claude/commands/codexspec/` | **derived** | — | — | self-bootstrap install artifact — do NOT edit (see constitution) |
| `tests/` · `hooks/` · `.github/` | MAINTAINER | ❌ | ❌ | dev & CI |
| `extensions/` | dev-facing | ❌ | ❌ | extension system (contributors) |
| root `README*.md` · `LICENSE` · logo SVGs | USER-facing (repo) | README/LICENSE auto-added to sdist | — | README translations stay at **root** (GitHub convention) |
| `assets/workflow/` | USER-facing (repository docs) | ❌ | ❌ | Generated light/dark README workflow PNGs and freshness manifest; editable sources/tooling live under `internal/workflow_diagrams/` |

## The Packaging Boundary (critical)

Defined in `pyproject.toml`:

```toml
[tool.hatch.build.targets.wheel]
# Only the two script subdirs that `codexspec init` actually copies.
force-include = { "templates" = "codexspec/templates",
                  "scripts/bash" = "codexspec/scripts/bash",
                  "scripts/powershell" = "codexspec/scripts/powershell" }

[tool.hatch.build.targets.sdist]
include = ["/src", "/templates", "/scripts/bash", "/scripts/powershell",
           "/codexspec-icon.svg", "/codexspec-logo-dark.svg", "/codexspec-logo-light.svg"]
```

**Why only `bash/` + `powershell/` subdirs are listed (not all of `scripts/`)**: `force-include` does **NOT** respect `.gitignore`. Including the whole `scripts/` dir would sweep in `scripts/python/.env` (a live Telegram bot token), notify logs, and maintainer automation scripts. Listing only the two user subdirs **is** the enforced boundary.

`codexspec init` (see `src/codexspec/__init__.py`) then copies `scripts/bash/*.sh` (unix) / `scripts/powershell/*.ps1` (windows) into the user's `.codexspec/scripts/`. **Nothing else under `scripts/` is ever read by `init`.**

### Optional command-fragment authoring boundary

The fragment mechanism is repository-maintenance tooling, not an installation feature:

- `internal/command_templates/sources/<command>.md` exists only for commands that explicitly opt in. Its same-named `templates/commands/<command>.md` is a tracked generated output.
- `internal/command_templates/fragments/` holds literal, parameterless, non-nested fragments referenced by opted-in sources.
- `internal/command_template_fragments.py --write` synchronizes complete outputs; `--check-distribution` validates sources, outputs, and tracked Claude/Codex self-bootstrap artifacts without writing.
- Commands with no internal source remain directly authored in `templates/commands/`.
- The pre-existing plugin-only `.claude` commands `review-python-code.md` and `review-react-code.md` remain compatibility artifacts: fragment tooling neither derives, rewrites, nor removes them.
- Complete `templates/commands/` files and the separately loaded `templates/review-code/` resources cross the packaging boundary. Internal sources, fragments, and renderer code remain excluded from wheel and sdist contents, and `codexspec init` has no fragment awareness.

**Verification** — run before any packaging change, confirm the result shows ONLY `bash/` and `powershell/`:

```bash
uv build
python3 -c "import glob,zipfile; \
print([n for n in zipfile.ZipFile(glob.glob('dist/*.whl')[0]).namelist() if 'scripts/' in n])"
```

## `docs/` is a mkdocs build source, NOT a docs store

- `docs_dir: docs` (`mkdocs.yml`). Everything published at <https://zts0hg.github.io/codexspec/> comes from `mkdocs build` of `docs/`.
- `exclude_docs` (`mkdocs.yml`) keeps non-language folders off the site: `/plans/`, `/i18n/`, `/internal/`.
- i18n plugin (`docs_structure: folder`): each `docs/<lang>/` is one language; **`en` is `default: true` → served at the site root** (no `/en/` prefix); other languages at `/<lang>/`.
- Consequence: **README translations do NOT belong in `docs/`.** They are GitHub repo-level READMEs and stay at the repo **root**. Placing them in `docs/` would be conceptually wrong and risk them being built as site pages.

## Google Search Console verification

Only `docs/en/google*.html` is effective — `en` is the default language, so it is served at the site **root**, which is where Google verifies. A repo-**root** copy of the same file is **dead** (outside `docs_dir`, never built or deployed) — do not re-add one.

## Decision Rule: where should a new file go?

Ask: **"Will an end user of `codexspec` need this at runtime?"**

- **Yes** (CLI behavior, a complete template, a script they receive via `init`) → a shipping path: `src/codexspec/`, `templates/`, or `scripts/bash/`·`scripts/powershell/`.
- **No** (only for developing / testing / publishing / operating CodexSpec) → an internal path: `internal/` (ops), `scripts/python/` (automation), `docs/internal/` (reference assets), `.codexspec/memory/` (governance), `tests/`, `hooks/`, etc.

**Caveat**: the include/force-include lists above are **explicit, not wildcards**. Adding a new internal subdir under `scripts/` or `templates/` does NOT auto-exclude it — but adding a new *user* subdir will NOT auto-ship either; you must extend the include lists deliberately. Adding a new non-language folder under `docs/` requires adding it to `exclude_docs` to keep it off the site.

## Known Gotchas

- **`scripts/python/.env` holds a live Telegram bot token** (plus `.venv/`, `logs/`). It must NEVER appear in a package. The narrowed `force-include`/`include` is what guarantees this — do **not** widen them to all of `scripts/`.
- **`force-include` ignores `.gitignore`** — a file being gitignored does NOT keep it out of the wheel if its parent dir is force-included.
- **Logo SVGs** (`codexspec-logo-dark.svg` / `codexspec-logo-light.svg`) must stay at repo **root**: README `<picture srcset="…">` resolves relative to the README's directory, so moving them breaks the logo on GitHub/PyPI.
- **`.claude/commands/codexspec/`** is a self-bootstrap install artifact — edit `templates/commands/` instead (see constitution → "Self-Bootstrap").
- **The sdist is a strict allowlist** (its `include` is restrictive), but hatchling still auto-adds metadata files (`pyproject.toml`, `README.md`, `LICENSE`, `PKG-INFO`, `.gitignore`).
- **`scripts/python/` tooling is heavily test-coupled**: `tests/scripts/python/` (400+ tests) import these modules via `sys.path` pointing at `scripts/python`, and the `.venv` lives there too. Relocating `scripts/python/` is a dedicated migration, not a casual move.

---

*This document is the authority on repository layout and the user/maintainer packaging boundary. Keep it updated whenever top-level paths or `pyproject.toml` includes change.*

## Standalone cleanup helper

`src/codexspec/cleanup_runtime.py` provides the private JSON interface for
review rounds and authorized cleanup. Initialization installs the same bytes
as `.codexspec/scripts/cleanup-helper.py` on every platform. Claude command
installation also places `cleanup-helper.py` beside the plugin commands.
Python 3.11+ and Git suffice. The agent entry is `cleanup`. No public
terminal command or configuration switch is added.

Review results remain in the external repository store. Each review saves
its report and evidence in `rounds/<round>/` under `features/<full-feature-name>/`
or `standalone/`. Only `work/` inside that round holds disposable copies.
Keep receipts, results and ledgers outside disposable work. Each defect
review's `producer.json` and the feature's `loop.json` record the active
CodexSpec version as `producer_version`. The ledger tracks each round ID,
reviewed fingerprint, outcome and unfinished work. Reuse only compatible
rounds of the same feature. After an upgrade, recheck unfinished work from
code and formal documents and run a fresh complete review.

Inspect older layouts in place for cleanup only. A verified merge into the
local default branch makes all attributable cache entries eligible, including
direct reviews and incomplete rounds or ledgers. Skip use checks and report
comparisons for features. Keep unmerged or unverified caches intact.
Show standalone reviews only without a feature filter and check their use
separately. Retain running, held or uncertain work. Recheck each approved
location, its contents and ownership, and any required merge evidence.
Remove selected results before the ledger. Keep formal records independent
of runtime files.

The distribution gate checks both upcoming helpers
and the command menu of the published tag. Only releases that include the
cleanup command require the cleanup helper.

## Standalone commit helper

`src/codexspec/commit_runtime.py` is the shared, complete standard-library-only
runtime. Init copies it as `.codexspec/scripts/commit-staged-helper.py` on every
platform. Claude command installation also copies it beside the command Markdown
files so the marketplace plugin root contains its runtime. These are derived
copies: regenerate through init and verify with distribution tests. No packaging
allowlist is widened and nothing under `scripts/python/` is included.

Claude command installation also derives `hooks/hooks.json` inside
`.claude/commands/codexspec/` from `src/codexspec/commit_guidance.py`. The repository
is the plugin root for the shared review-resource release: its marketplace entry
explicitly lists public and compatibility command files under that directory and
separately declares its `hooks/hooks.json`, while the commit command
resolves its bundled helper below the same directory and review resources below
`templates/review-code/`. Publish the new tag before updating the marketplace source
root, components, ref and version together. Until then, marketplace metadata retains
the preceding release's root and component layout; development bundle tests exercise
the new repository-root layout separately from that published entry.
The hook emits the same commit rule as installed project context without requiring
project initialization or a persistent CLI.
The distribution check includes this generated JSON; no maintainer runtime or
additional top-level scripts directory is shipped.

## Repository-only maintenance entries

The authored .claude/commands/codexspec/translate-docs.md,
check-i18n-semantics.md, update-workflow-diagrams.md and release.md are maintenance-source
exceptions, rather than installed copies of public templates. The first two use
internal/references/doc-translation.md for root README and site documentation.
Diagram maintenance uses internal/workflow_diagrams/README.md.
Release maintenance uses internal/references/release.md and internal/release.py.

internal/maintainer_doc_skills.py derives their native Codex SKILL.md counterparts
under .agents/skills/codexspec-translate-docs/,
.agents/skills/codexspec-check-i18n-semantics/ and
.agents/skills/codexspec-update-workflow-diagrams/ and
.agents/skills/codexspec-release/. Generate with
python -m internal.maintainer_doc_skills --write and verify with --check.
The existing command --check-distribution gate verifies the same source-derived
bytes and retains rejection of unknown artifacts. Do not hand-edit these Codex
copies or move these tools into public command templates.

internal/doc_translation.py provides read-only inventory and Markdown checks;
translation and semantic assessment remain agent work. Neither helper, shared
instructions nor host entries is packaged or installed into user projects.
The existing public command set and package allowlists remain unchanged.
Marketplace commands explicitly select public and compatibility Markdown files;
never expose the full directory containing these internal entries. Distribution
checks enforce both command coverage and the internal boundary.

## Repository workflow diagrams

`internal/workflow_diagrams.py`, `internal/measure_workflow_svg.py` and
`internal/workflow_diagrams/` are maintainer-only authoring, translation,
generation and validation resources. Generated editable draw.io files remain
under the internal directory; the 16 display PNGs live in `assets/workflow/`.
Root READMEs use locale-specific theme-aware links. The site build registers
these same PNGs with `hooks/workflow_assets.py` and publishes them under
`assets/workflow/`, without maintaining copies in `docs/`. Neither these tools nor
assets enter the package or user-project initialization; packaging allowlists
remain unchanged. See `internal/workflow_diagrams/README.md` for maintenance.
