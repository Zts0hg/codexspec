# Design: CI/CD Efficiency

**Related Spec**: [spec.md](spec.md)
**Confirmed Requirements**: [requirements.md](requirements.md)
**Created**: 2026-12-11
**Status**: Design baseline

## Context

Preserve the verification obligations while reducing actual repeated work. The
six OS/Python combinations, native Windows sentinel and ordinary package/install
checks remain. Discovery evidence establishes major local duplication and an
expensive full matrix for a two-field marketplace update. The new 14-case real
Git/hook profile records 136.83 seconds, 1,368 parent-process subprocess.run calls
and 288 Git-local-variable discovery calls consuming 10.49 seconds.

## Architecture & Components

### C1 — Maintainer evidence and obligation inventory

- **Responsibility**: retain discovery-evidence.md and extracted baseline; add
  accurate test/fixture duration, subprocess counts and before/after results.
  Map every old verification obligation to retained execution or validated reuse.
- **Interface**: feature evidence JSON/Markdown and ignored raw logs/profiles;
  pytest JUnit/duration/coverage outputs for current-target execution evidence.
- **Covers**: REQ-001, REQ-002, REQ-006, REQ-009, NFR-001, NFR-002.

### C2 — Conservative CI selection and reference validation

- **Responsibility**: new standard-library-only internal/ci_policy.py distinguishes
  complete verification from a narrowly proved marketplace ref/version update.
  It consumes committed Git objects, not potentially redirected worktree files.
  Unknown changes or evidence select complete verification.
- **Interface**: a CLI assessment accepts explicit base/head object IDs and the
  GitHub repository identity. It emits a JSON decision plus fixed GitHub outputs
  for mode, marketplace_changed and reason. Reference validation separately
  verifies the current entry and referenced immutable tag. API/JSON/Git failures
  never produce a successful reused result.
- **Covers**: REQ-002, REQ-004, REQ-005, REQ-007, REQ-010, NFR-001, NFR-002.

Only a regular modified .claude-plugin/marketplace.json is eligible for the narrow
mode. Parse JSON strictly (reject duplicate keys/non-finite constants), select a
unique codexspec entry and compare all other data unchanged. Only canonical
version/source.ref values may differ. The source repository/root, command list,
hooks and every other entry/field remain equal. Added/deleted/renamed/symlinked
files, additional changes, unresolved refs or unsafe input shape select full.

For narrow eligibility, the referenced tag resolves to a commit already merged
in the current history, and the current and tag Git inventories are identical
apart from the exact marketplace blob. Compare byte-preserving recursive leaf
records including paths, modes and object IDs, including submodules. This binds
source, dependencies, tests, workflow/environment declarations and policy files.
The CLI version is one unambiguous module-level literal assignment in parsed tag
source; comments, docstrings, repeated bindings or invalid syntax do not establish
that declaration. Count definition, import, exception and pattern binding fields
as well as Name assignment/deletion nodes; wildcard imports leave the name set
unknown. This proves a source declaration, not arbitrary runtime Python behavior.
No tag code is imported or executed for this check.

Validate the tag's package/CLI version, exposed public/compatibility commands,
hook/helper/review resources and repository-root layout. SessionStart must contain
one unfiltered exec-form native Git handler with the supported single quoted
printf payload and managed commit guidance; validate its nested shape, command,
arguments and any history block without executing tag-owned commands. This
reference contract applies in both modes and reads tag-owned content, including
when the current checkout differs. No internal maintenance command becomes exposed.

The reused proof is a successful **full verification of that immutable released
source**, not a general certificate for a new environment. Read trusted Actions
results from the same repository, CI workflow path, push-to-main event and exact
tag commit. Require a successful complete run with all six expected matrix jobs,
lint and package build; require their actual mandatory test/build steps successful,
including native Windows verification on both Windows jobs. A narrow previous run
or skipped steps cannot certify a tag. Record the source run ID/URL and scope.

A missing, stale, failed, malformed, inaccessible or non-applicable proof selects
full current-target execution rather than silently skipping it. Independent
reference-contract failures remain blocking; selecting full must not hide an
invalid requested ref. Changes in any relevant environment/dependency declaration
or unknown scope select full. Policy-test release fixtures derive the synthetic tag version from the copied
package under test, independently of the still-published marketplace pointer.
The version-preparation case exercises that deliberate release-order mismatch.
Source identity crosses every independent job boundary: assessment exports the
immutable tag commit covered by the proof, and reference exports the commit it
actually validated after its own checkout. Before accepting narrow omission, the
aggregate requires canonical object IDs and exact equality. Missing, malformed
or changed identities block success. Full mode retains its complete obligations;
its reference validation cannot be replaced by successful current-source tests.

Validate tagged CLI and helper Python by compilation only, with inherited compiler
flags disabled. AST parsing/equal bytes alone are insufficient format proof.
Retain the separate version-declaration, byte-equality, hook and resource graph
checks. No tag-owned program or import is executed, and compilation does not
claim arbitrary runtime behavior or safety.

This closed, typed pointer-update proof is the only
cross-commit runtime-result reuse introduced by this feature.

### C3 — Workflow routing and current-target aggregation

- **Responsibility**: ci.yml adds assessment, applicable reference checks and one
  final verification gate. Complete mode retains existing lint/launcher execution,
  all six platform/Python jobs, Windows sentinel and package-content/Twine checks.
  Marketplace mode runs JSON/applicable pre-commit checks and focused reference,
  plugin/packaging-contract checks backed by C2's full released-source proof.
- **Interface**: fixed mode outputs feed job conditions. The final gate evaluates
  selection, every expected job result and the narrow source handoff for that mode; failure/cancellation or
  unexpected skips prevent success. Unknown/failed assessment cannot yield a
  successful empty workflow.
- **Covers**: REQ-002, REQ-003, REQ-004, REQ-005, REQ-007, REQ-008, REQ-009,
  NFR-001, NFR-002.

Retain current triggers, and add CI policy files to their path coverage. PR
concurrency cancels only obsolete runs for the same PR; main runs use per-commit
identity and are not cancelled merely because another main commit is pushed.
A cancelled obsolete PR result never substitutes for the current head's pass.
Full matrix tests still collect coverage for every combination and upload timing,
JUnit and coverage artifacts with unique matrix names. Preserve the three-case,
zero-skip Windows sentinel. Build still validates actual archives. Documentation
and publisher integrity/order checks remain unless equivalence is established.

### C4 — Measured test execution improvements

- **Responsibility**: keep every existing test and assertion, reduce repeated
  native Git environment-name discovery in tests/automation_test_support.py,
  and execute each complete matrix suite with two isolated pytest-xdist workers.
- **Interface**: current pytest entry points plus -n 2 and --durations/JUnit output
  in matrix jobs; developer serial mode remains available. The fixture helper
  continues returning a fresh environment on every call.
- **Covers**: REQ-002, REQ-006, REQ-009, NFR-001, NFR-002.

Cache only the Git-local variable **name catalogue**, never environment values,
Git command results, repository state or identity. Use a bounded in-process cache
bound to resolved native Git executable identity/stat and execution selectors;
PATH/binary/selector changes invalidate it. Unknown/script launchers and failed
catalogue discovery retain fresh discovery. Every call re-reads os.environ and
removes the catalogue plus the conservative fallback set, protecting hostile
caller indexes/configuration. Retain explicit per-repository fixture identities.
The catalogue optimization extends the existing GitRunner pattern of retaining
names while rebuilding the environment and changes tests only.

Nested launcher probes use a private JUnit output and assert the caller's hook
report remains byte-identical. Retain the original real HTTP integration tests;
a native socket control forces deadline expiration after headers to verify EOF
and harmless late-write failure without depending on a timer race.

Two workers use independent process and pytest temporary roots. No inherited
fixed PYTEST_ADDOPTS basetemp is introduced. Failures/crashes remain failures;
there is no assertion-rerun-to-green plugin or reduced collection. Validate serial
and parallel executed case identities/results and covered product lines before
accepting parallel scheduling. New subprocess/caller-index/PATH-switch controls
verify fixture optimization. Keep native Windows checks serial and unskippable.

#### Caller-index reservation correctness during race investigation

An actual matrix failure exposed a pre-existing device/inode reuse error in
shared distill index finalization. Restore the existing caller-owned-state
contract rather than weakening its test. Keep a random marker in the native
index.lock reservation and the candidate index in a private directory on the
original index filesystem. Validate identity and marker before publication and
cleanup; flush the candidate, retain mode 0600 and atomically replace the index.
Prepare and fsync the complete marker privately before atomically claiming the
native reservation. POSIX uses a no-clobber hard link and retains its private
alias to pin the inode; Windows uses exclusive rename. Validate the expected
platform link count. Retain raw-descriptor ownership until stream construction
succeeds, closing it once if construction fails. Keep the real writer-close
boundary required by Windows. Publish only after complete ownership proof;
foreign or unknown reservations remain untouched. Initialization failure before
acquisition leaves no native lock, so an ordinary retry can recover.

This is a correctness repair under REQ-006/NFR-001 and the confirmed distill
caller-state requirements, not a speed exemption or new public API. Preserve
all original real-Git assertions and add deterministic recycled-identity and
vanished-reservation controls. Propagate the standard-library source through
normal init to both helper copies and installation hashes. Recheck archives,
fresh installation/update and every supported native platform before acceptance.
Map unchanged covered lines by source offsets around the replaced ownership
function; report its new coverage and behavioral controls separately.

### C5 — Local release sequencing and recovery guidance

- **Responsibility**: internal/references/release.md and a maintainer CI reference
  distinguish static pre-commit preparation from the native commit hook's full
  suite. Prepare static checks using the existing manual hook stage (pytest is
  declared pre-commit-only), then let the guarded commit run native hooks once.
  A version commit still cannot be pushed before its required tests pass.
- **Interface**: existing commit-staged protocol/index and publisher remain;
  no public command or package/init runtime is added. Continuation validates
  retained target-bound evidence instead of blindly replaying a whole sequence.
- **Covers**: REQ-003, REQ-005, REQ-007, REQ-008, REQ-009, REQ-010, NFR-002.

Document continued automatic recovery for proven external faults, retrying only
unpassed work and preserving applicable successes. Actual code/test defects still
require investigation and repair. Do not impose an automatic retry-stop budget.
Package-before-tag-before-marketplace, original upload bytes/hash verification,
clean source checks and native commit ownership remain binding.

## Key Design Decisions

### D1 — Prove a closed marketplace update; retain broad fallback

A two-field pointer update can reuse the referenced tag's full successful source
verification only with exact relevant inventory equality and fresh contract checks.
A generic SHA/tree cache cannot prove every Git/environment-sensitive test input.
Therefore generic PR-to-main/full-suite reuse is not introduced without additional
proof; those runs remain complete and benefit from C4. Incomplete equivalence
never becomes an optimistic pass.

- **Alternatives**: unconditional path-based skip, name-only CI success, arbitrary
  cross-commit cache, reducing the matrix; rejected because they can omit obligations.
- **Trade-off**: legitimate broad checks remain where proof is unavailable.
- **Covers**: REQ-003, REQ-004, REQ-005, NFR-001.

### D2 — Preserve distinct environments until equivalence is established

The lint/launcher lane can use uv/locked development dependencies while matrix
jobs use pip's compatible dependency resolution. Retain its full suite for broad
changes until those input obligations are proved equivalent. Likewise retain
separately resolved docs builds and publisher source-integrity checks rather than
assume identical commands imply identical inputs. Narrow marketplace mode avoids
unaffected full executions through the released-source proof, not a blanket skip.

- **Trade-off**: fewer claimed eliminations than a naive count of repeated names;
  observed coverage is preserved. Static checks, opt-in package checks and genuine
  environment compatibility are not discarded.
- **Covers**: REQ-002, REQ-003, REQ-007, NFR-001.

### D3 — Parallel test scheduling preserves the test set

Use pytest-xdist as a development-only dependency with two workers, leaving
production dependencies and supported runtimes unchanged. Its standard worker
isolation and pytest-cov integration are verified with real local/CI execution,
not accepted from documentation alone. No broad test deletion, reduced assertions,
new skip rules or removal of native platform cases is permitted.

- **References**: https://pytest-xdist.readthedocs.io/en/stable/distribution.html;
  https://pytest-cov.readthedocs.io/en/latest/xdist.html.
- **Trade-off**: small development dependency and bounded worker resource use;
  correctness/collection/coverage controls gate adoption.
- **Covers**: REQ-006, REQ-009, NFR-001.

### D4 — Eliminate local duplication by sequencing, not bypass/cache

The native guarded commit remains the owner of its required hook verification.
Static preparation does not independently run another successful full suite
immediately before it. Preserve the source/index identity checks and all native
hooks. Diagnostic profiling/before-after experiments have their own explicit
purpose and are not misreported as redundant gate executions.

- **Covers**: REQ-003, REQ-005, REQ-008, REQ-010.

## Evidence Contracts

C2's decision contains schema version, requested base/head, mode, reason, relevant
tag/commit and optional successful proof run ID/URL. It contains no credentials or
shell code. API payloads are validated data; paths/arguments are never evaluated.
Git reads and API pagination must complete successfully to establish a proof.
Unknown schema/input shape invalidates reuse. Contract tests inject API responses
for success, wrong repo/SHA/workflow, incomplete matrices, failed/skipped steps,
pagination/errors, tag movement and source/environment changes.

C1/C4 records contain case identity, outcome/skip reason and timing plus comparable
source/environment/command identity. Before/after reports distinguish test execution
from waiting and do not sum simultaneous jobs as wall time. Required native cases
must be executed on actual Windows; local modeling is supplemental evidence.

## Requirements Coverage

| Requirement | Design coverage |
| --- | --- |
| REQ-001 | C1 |
| REQ-002 | C1, C2, C3, C4, D2 |
| REQ-003 | C2, C3, C5, D1, D2, D4 |
| REQ-004 | C2, C3, D1 |
| REQ-005 | C2, C3, C5, D1, D4, Evidence Contracts |
| REQ-006 | C1, C4, D3 |
| REQ-007 | C2, C3, C5, D2 |
| REQ-008 | C3, C5, D4 |
| REQ-009 | C1, C3, C4, C5, Evidence Contracts |
| REQ-010 | C2, C5, D4 |
| NFR-001 | C1..C4, D1..D3 |
| NFR-002 | C1..C5, Evidence Contracts |
