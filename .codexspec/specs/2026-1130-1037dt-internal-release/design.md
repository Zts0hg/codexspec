# Design: Internal Release Workflow

**Status**: Reviewed
**Related Spec**: spec.md
**Confirmed Requirements**: requirements.md

## Architecture & Components

### C1: Entry and procedure

**Covers:** REQ-001, REQ-002, REQ-003, REQ-005, REQ-006, NFR-001

Author `.claude/commands/codexspec/release.md` and derive the native Codex skill with
the existing `internal.maintainer_doc_skills` renderer. Both load
`internal/references/release.md` as the authoritative procedure. It defines workspace
routing, version selection, skill composition, local/remote gates, publication ordering,
state-based recovery and the final report. The previous runbook becomes a pointer with
historical evidence; the obsolete fixed-series convention records its replacement.

### C2: Deterministic release checks

**Covers:** REQ-003, REQ-004, REQ-006

Add standard-library-only `internal/release.py` with read-only subcommands:
`next-version [--version X.Y.Z]`, `preflight [--test]`,
`artifacts <directory>`, and `verify-upload <directory> [--test]`.
All operate relative to an explicit repository root (`--root`, default script repository).
Versions use canonical nonnegative X.Y.Z syntax; explicit overrides may change series.
Read TOML via tomllib and CLI version via AST, never import application code to get version.
Preflight compares pyproject/CLI/uv lock/installation inventory, rejects tracked or untracked
changes and unexpected Git overrides, and for production requires HEAD equal remote main
and no existing local/remote target tag. Remote lookup failure is an error.
Artifact inspection verifies one wheel and one sdist, package name/version and internal
distribution exclusions before upload, returning filenames and SHA-256.
Verify-upload reads the selected official index's version JSON, compares filenames and
hashes, rejects mismatches/yanked/extra files, and returns matching/missing files. A 404
means absent; other HTTP/network/schema errors remain failures. Missing files are reported
as incomplete rather than silently treated as verified.

### C3: Publisher shell

**Covers:** REQ-004, REQ-006

`publish.sh [--test] [--skip-tag]` retains TestPyPI and explicit upload-only operation.
Removed options are errors before side effects. No source edits, staging, commits or
marketplace actions. Use fail-fast shell execution, explicit repository root, and uv
locked checks. Sequence: preflight -> distribution and maintainer checks -> clean
operation-owned dist output -> build -> artifact metadata + twine check -> inspect online
state -> upload -> verify both hashes -> tag/push when applicable. Normal publication
refuses pre-existing index files and directs recovery through the skill; it does not
silently skip partial uploads. Keep built artifacts on upload failure.

### C4: Distribution and documentation boundary

**Covers:** REQ-001, REQ-005, NFR-001

Extend the internal-entry allowlist and renderer registration without changing public
metadata, templates or package includes. Marketplace `commands` explicitly lists public
command Markdown files plus the two existing compatibility review commands, excluding
maintainer entries. Preserve root, hooks, current ref and version. Repository validation
compares the list to the public template set plus compatibility files, preventing drift.
This path form is supported by Claude's official plugin manifest reference:
https://code.claude.com/docs/en/plugins/manifest-reference#commands
Update AGENTS/CLAUDE/constitution exception, layout guide and CI path filters for the
internal release module and publisher. Checks must detect missing release entries and
accidental public/plugin exposure.

## Key Design Decisions

1. **Compose rather than reimplement skill behavior.** C1 invokes existing notes/commit
   skills. No new Git commit helper or release ledger is needed. **Covers:** REQ-002, NFR-001.
2. **Recovery is orchestration backed by read-only evidence.** Remote state and retained
   exact artifacts are authoritative; preserve the chosen version/commit in the active
   release context and report them at interruption. If a partial remote upload exists
   but matching local bytes cannot be recovered, stop instead of rebuilding and assuming
   byte equivalence. **Covers:** REQ-006.
3. **Script remains directly verifiable.** Preconditions and archive/hash checks are
   executable and tested; exact CI semantics and semantic release text remain skill work.
   Production preflight proves remote main identity, not CI success. **Covers:** REQ-004, REQ-005.
4. **Explicit plugin file list.** Keep host entry naming and helper-relative paths while
   excluding internal commands. Avoid moving all installed commands or broadening packaging.
   Accepted cost: repository checks enforce list synchronization. **Covers:** REQ-001, NFR-001.

## Requirements Coverage

| Requirement | Components |
|---|---|
| REQ-001 | C1, C4 |
| REQ-002 | C1 |
| REQ-003 | C1, C2 |
| REQ-004 | C2, C3 |
| REQ-005 | C1, C4 |
| REQ-006 | C1, C2, C3 |
| NFR-001 | C1, C4 |

## Risks and Verification

Publishing is irreversible: tests replace upload/build executables and use isolated Git
remotes; no TestPyPI or PyPI publication is performed during feature verification.
Network errors do not prove absence. Do not rebuild away retained upload evidence.
