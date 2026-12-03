# Design: Tool Runtime Reliability

**Related Spec**: [spec.md](spec.md)
**Confirmed Requirements**: [requirements.md](requirements.md)
**Created**: 2026-12-02
**Status**: Ready for planning

## Context

The fixes span existing independent shell resolvers, one shared Python commit
runtime, init delivery, and authored command instructions. Keep those distribution
boundaries and existing CLI/result schemas. No new external runtime dependency
or public command is needed.

## Architecture & Components

### Feature-creation scripts

- **Responsibility**: Allocate a new full directory/branch without adopting
  existing state. Bash and PowerShell preserve their current worktree-enabled
  delegation and non-Git opt-out paths.
- **Interface**: Existing --name / -ShortName invocations and output formats.
  In-place creation validates storage ancestors (including supported Windows
  reparse redirects), checks an existing branch without swallowing Git errors,
  exclusively creates the feature directory, then checks successful branch
  creation before writing requirements. Bash mkdir without -p reserves the
  feature directory; PowerShell reserves its name with a FileMode.CreateNew
  marker before New-Item (without -Force), rechecks the directory under that
  reservation, and removes its owned marker in finally. New-Item alone uses
  idempotent directory creation and does not establish exclusive ownership.
  Remove only a known empty directory owned by this failed attempt.
- **Covers**: REQ-001, NFR-002

The delegated Python worktree helper enforces the same allocation boundary. Before
recording a new managed identity, it rejects an existing feature path in the
invoking/primary checkout or either selected baseline tree. Existing managed
records retain their explicit continuation and interrupted-creation recovery.
Worktree admission rejects redirected storage before Git checkout; artifact
validation rejects symlinks and Windows reparse points before publication.

### Installed entry-point delivery

- **Responsibility**: Source and installed directly invoked Bash files have
  executable permissions; copying still preserves their bytes.
- **Interface**: Existing init loops in src/codexspec/**init**.py; after safe
  byte copying, set executable bits on the actual Bash entry points, repairing
  pre-existing non-executable copies. The documented three entry points have
  tracked source executable modes. Do not mark source-only common.sh merely
  to satisfy a test. No packaging allowlist expansion.
- **Covers**: REQ-002, NFR-001, NFR-002

### Bash and PowerShell review inventory

- **Responsibility**: Preserve exact selected scope and classify selected
  objects, without relying on display filtering or suppressed producer errors.
- **Interface**: Existing schema_version 1 success/error JSON, selectors and
  counts. Every inventory diff/diff-tree passes --ignore-submodules=none.
  Required producer failures return structured errors before success output.
  Quiet diff distinguishes 0/1/failure; required ls-files, ls-tree, cat-file,
  rev-list and empty-tree operations check exit status.
- **Bash transport**: Capture required NUL-delimited output into an owned OS
  temporary file before parsing; trap cleanup. This retains Bash 3.2 support
  and producer status. Encode every U+0001–U+001F control character as JSON
  escapes after backslash/quote escaping.
- **PowerShell transport**: Reuse Invoke-GitRaw status/result contracts and
  ConvertTo-Json, preserving NUL-delimited output. Binary classification of
  historical blobs must use byte-preserving process output, not decoded text;
  check process failure before classification. Current file-read failures also
  return structured errors rather than being interpreted as text.
- **Ref identity**: Keep full namespace-qualified refs internally for resolution;
  retain caller-facing display spelling where compatible. Select configured
  remote from branch.<name>.remote, not splitting upstream text at slash.
  Resolve branch candidates before tag fallback; explicit full refs remain
  exact. Compare full local branch names, and strip the actual longest matching
  remote prefix for remote-tracking names. Keep optional discovery fallbacks.
- **Classification**: Historical selectors read mode/blob from selected end
  tree, or selected start tree on deletion, using literal paths. Current scopes
  use index gitlink mode and actual worktree types, avoiding stale index symlink
  classification after type replacement. Preserve existing missing semantics.
- **Arguments**: Reject empty option values before assignment. Bound parent
  decimal strings against available parent count before integer conversion.
- **Covers**: REQ-003, NFR-002

### Shared staged-commit runtime

- **Responsibility**: Snapshot is valid only after a successful complete
  selected-index comparison. Tree equality determines history-only semantics.
- **Interface**: src/codexspec/commit_runtime.py remains standalone Python 3.11+
  and source of all byte-identical installed copies. Preserve index_file,
  workspace, head, tree, merge_heads and default_message shape.
- **Behavior**: Use checked tri-state cached quiet diff with explicit inclusion
  of submodules. Do not return snapshot on failed diff. Only equal-to-HEAD
  merge tree may include default_message. Preserve root/non-merge behavior.
  Prepared-tree changed-path verification also overrides submodule filtering.
- **Covers**: REQ-004, NFR-001, NFR-002

### Authored command sources and generated host entries

- **Responsibility**: Correct inputs and prerequisites in shared authored
  sources, generating templates and both installed host trees.
- **Description inputs**: Add --ignore-submodules=none to staged name-status/full
  reads, PR name-status/full three-dot reads, and release full two-dot reads.
  Retain endpoints and selected index. Do not change global/local Git settings.
- **Checklist**: Authored script frontmatter uses existing --paths-only /
  -PathsOnly modes. Instructions verify selected directory and spec.md, deriving
  available optional context from files when AVAILABLE_DOCS is absent.
- **Onboard**: Replace unconditional no-Git/no-Git-state claims with explicit
  worktrees:false opt-out and routing prerequisites. Scaffold after ready;
  scan cannot stage or commit knowledge.
- **Covers**: REQ-005, REQ-006, REQ-007, NFR-001, NFR-002

### Regression and distribution checks

- **Responsibility**: Exercise actual installed entry points and real Git
  states, preserving caller state while exposing previously hidden defects.
- **Interface**: Existing pytest fixtures and Bash/PowerShell test directories,
  tests/test_staged_commit_cli.py, tests/test_commit_runtime_distribution.py,
  tests/test_codex_integration.py and command-template checks.
  Add targeted cases in these locations or clearly scoped new regression files.
  Tests create repositories outside source/worktree parents with explicit
  identities and sanitized Git-local environment. No production network required.
- **Covers**: REQ-001–007, NFR-001, NFR-002

## Key Design Decisions

### Decision 1: Keep shell entry points and shared Python runtime in their existing roles

- **Context**: Bash and PowerShell are shipped platform assets; the commit helper
  already has one portable Python source.
- **Decision**: Repair shell parsers in place and commit behavior once in the
  shared runtime. Regenerate complete host artifacts through existing tooling.
- **Alternatives**: Replacing all parsers with a new Python resolver would add a
  runtime/distribution migration unrelated to the repairs.
- **Trade-offs**: Mirror behavior in two shell implementations and verify parity.
- **Covers**: REQ-001–007, NFR-001

### Decision 2: Separate producer success from parsing and classification

- **Context**: Bash process substitution hides exit codes; quiet diff exit 1
  indicates differences rather than failure.
- **Decision**: Capture, validate, then parse; classify historical data from Git
  objects and binary bytes rather than current files.
- **Alternatives**: Pipe-only parsing or set -e alone does not distinguish these
  failures and changes Bash control-flow semantics.
- **Trade-offs**: A bounded temporary file in Bash and checked process results
  in PowerShell; no persistent repository state.
- **Covers**: REQ-003, REQ-004

### Decision 3: Override display settings per read

- **Context**: User ignore policy is legitimate for display but cannot define
  staged-content equality or the completeness of a selected review.
- **Decision**: Use --ignore-submodules=none on relevant reads, preserving the
  user's configuration and exact comparison/index.
- **Alternatives**: Rewriting Git configuration violates confirmed boundaries;
  fixing only snapshots leaves semantic diff consumers incomplete.
- **Trade-offs**: Explicit flags repeated at a bounded set of consumers.
- **Covers**: REQ-003, REQ-004, REQ-005, NFR-002

### Decision 4: Permission correctness is an installation property

- **Context**: write_bytes creates fresh files without source executable bits.
- **Decision**: Validate source executable mode and actual post-init mode for
  fresh and existing destinations, including package-installed operation.
- **Trade-offs**: A direct-invocation test is necessary in addition to byte checks.
- **Covers**: REQ-002, NFR-001

## API / Interface Contracts

No new schema or public command. Existing success fields and selected index/range
remain. New failure cases use each resolver's existing structured error wrapper;
callers receive nonzero status and no successful partial inventory. Ref display
normalization must not silently change the selected SHA. Create-new and explicit
resume remain separate operations. Permission errors are repaired at installation
without weakening safe path/type preflight.
**Covers**: REQ-001–007, NFR-002

## Risks and Verification Boundaries

- PowerShell integer conversion and byte/string transport need execution-based
  tests, not inferred parity from source spelling.
- Windows directory redirects require native reparse-point rejection coverage;
  macOS results cannot establish that behavior.
- Existing resolver fixtures may assert short base_ref spellings. Keep the output
  spelling where possible while resolving a separate full identity internally.
- Documentation command tests execute prescribed Git arguments under all three
  ignore policy locations; placeholder/substitution ranges must remain intact.
**Covers**: REQ-001, REQ-003, REQ-005, NFR-001, NFR-002

## Requirements Coverage

| Spec requirement | Design coverage |
|---|---|
| REQ-001 | Feature-creation scripts; decisions 1 and API contract |
| REQ-002 | Installed delivery; decision 4; regression checks |
| REQ-003 | Review inventory; decisions 1–3; API/error contracts |
| REQ-004 | Shared staged runtime; decisions 2–3 |
| REQ-005 | Authored command inputs; decision 3 |
| REQ-006 | Checklist path-only setup and actual-file discovery |
| REQ-007 | Onboard prerequisite/scaffold instructions |
| NFR-001 | Regression/distribution checks; regenerated source-derived artifacts |
| NFR-002 | Per-operation overrides; original state/compatibility contracts |
