# Maintainer CI verification

CI assessment uses committed Git objects. Broad, mixed, version, policy and
unknown changes retain the locked lint/launcher full suite and all six floated
OS/Python suites (Linux, macOS, Windows; Python 3.11 and 3.12). Matrix suites use
two pytest-xdist workers, independent temporary roots and merged pytest-cov data.
Each combination retains JUnit, durations and coverage artifacts. Native Windows
junction checks run serially and require all three cases to pass without skips.
Build still inspects real wheel/sdist contents and runs Twine.

A narrow marketplace update may change only the CodexSpec version/source.ref
fields. The canonical tag must name an ancestor with matching package/CLI
version, valid root command/hook/helper/review layout and exactly the same Git
leaf inventory outside the marketplace blob. This includes dependency declarations,
lock file, workflow, tests, executable modes, symlinks and gitlinks. Strict JSON
rejects duplicate keys and nonfinite values. Floating-point metadata keeps its
exact parsed value and conservatively selects full verification; binary rounding
cannot establish equality for the narrow proof. The reference check is independent:
full fallback cannot hide a broken requested reference. The referenced tag's
SessionStart must have one unfiltered native Git command handler with the
supported quoted printf invocation and managed guidance. Missing, malformed or
nonworking nested handlers fail independently of current-checkout test success;
tag-owned commands are never executed by this validation. The tagged CLI and
matching helper/runtime must also compile under the reference job's supported
Python. Compilation disables inherited flags and does not execute tag-owned
imports or statements; it is distinct from proving runtime behavior.

Each reference check reads the tagged review index and validates the mode and
type of every required, indexed and distributed review resource. It reads the
remaining distinct review blobs together with `git cat-file --batch`, checking
object IDs, sizes, content hashes and framing. The check runs again after source
proof without sharing results. Missing or malformed data prevents reuse and
fails the independent reference check.

Reuse additionally requires successful full source CI from the same repository,
workflow path, push-to-main event and exact tag commit. Lint, all six matrix jobs,
native Windows steps and actual build/archive/Twine steps must have executed and
passed. A skipped/narrow run cannot certify source. Record the originating run URL
and tag commit in ci-decision.json. Assessment also exports that immutable
commit as a job output. The independently fetched reference exports the actual
commit it validates; narrow aggregation requires canonical IDs and exact equality.
A missing or changed source identity blocks reuse even when both jobs succeed. Missing/inaccessible/incomplete/untrusted data
selects full verification. This proof covers immutable released source; it is not
a generic result cache for a new environment. No generic PR-to-main reuse is
introduced because matching code trees alone do not bind every Git/environment
input. Distinct dependency-resolution lanes, docs builds and publisher integrity
checks remain until their equivalence is established.

The final aggregate check requires every expected job for the selected mode.
Failed/unknown assessment, failed/cancelled work or unexpected skips block it.
Only older runs for the same PR may be cancelled; distinct main commits retain
their verification. Observe checks for the exact current target after each push.

## Local commits and pushes

Install [both Git hooks](../../docs/internal/pre-commit-hooks-README.md).
A local Python commit with the matching push hook runs pytest with only `pytest.mark.self_bootstrap`
checks deferred. Tests that install the product in temporary projects still
run. Direct pytest runs, the full CI lint job and the OS/Python matrix retain
the repository copy checks.

The native `pre-push` hook checks each outgoing branch or tag tip, including
non-current branches and Markdown-only updates. It ignores ref deletions.
A mismatch blocks the push even if the working tree already contains a fix.
To inspect a commit locally, run
`uv run --locked --extra dev python -m internal.pre_push --check HEAD`
with the intended revision in place of `HEAD`. This checks that revision
without contacting a remote. Complete all other required checks before pushing.

## Local release verification

Prepare the static hooks with the manual stage.

```bash
uv run --locked --extra dev pre-commit run --all-files --hook-stage manual
```

Set `CODEXSPEC_FULL_CHECKS=1` for the authorized `codexspec:commit-staged`
invocation that creates the version commit. The native hook must run the
complete serial suite once, including the repository copy checks. Keep its
JUnit report at `dist/test-results/pytest-hooks.xml`. Retain an immutable
copy with the actual source and collection scope before later checks; nested launcher probes must
write private reports and preserve caller-owned report bytes. Do not bypass hooks or immediately duplicate
the full suite as preparation. Fresh profiling/parallel comparisons are distinct
experiments and must be labeled. Never inherit a fixed pytest --basetemp through
PYTEST_ADDOPTS; nested pytest processes need independent temporary directories.

For confirmed external capacity/network failures, keep target/run/evidence state
and automatically wait/retry unpassed work until required verification succeeds.
Unpassed work remains blocking. Diagnose actual test/code failures and repair
them; do not repeatedly rerun an unexplained failure as infrastructure. Retain
successful equivalent jobs; Actions can expose them again with new record IDs
without actually rerunning them. Separate queue time, executed test time and
recovery gaps when reporting performance. Publication ordering, source/index
ownership, original archive bytes and hash checks remain binding in
[the release procedure](release.md).

internal/ci_policy.py is maintainer-only and standard-library-only. It is not
packaged or copied by codexspec init. Native fixture Git discovery caches only a
bounded binary/selector-bound variable-name catalogue; every call rebuilds the
environment and clears caller-local Git variables. Real Git repositories and
explicit per-fixture identity remain required.
