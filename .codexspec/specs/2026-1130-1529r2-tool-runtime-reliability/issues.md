# Implementation Issues

## Ignored-submodule fixture staging on newer Git

- **Tasks**: T03, T07.
- **Evidence**: CI run 47088111943 failed in both Linux Python versions while
  creating the fixture's submodule-update commit. A Linux container with Git
  2.54.1 reproduced the failure: the index still held the old submodule commit
  after the configuration-overridden add command, so commit reported no staged
  changes. Local Apple Git 2.39.5 had accepted that preparation.
- **Correction**: Use `git add --force dependency` in the synthetic repository
  and assert that its staged pointer equals the child HEAD and differs from the
  previous parent-tree pointer. Keep the ignore settings enabled for the actual
  resolver assertions. Production code is unchanged by this fixture correction.
- **Verification**: Rerun the affected fixtures locally and in Linux, then run
  the complete CI matrix for the updated PR head. Earlier Windows junction
  reports passed on both Python versions; they do not establish the result of
  the updated head.

## Review resolver required-read and current-material defects

- **Tasks**: T03, T07.
- **Cause**: The current-material classifier gave index mode 160000
  precedence over an existing worktree replacement, so a gitlink replaced by a
  regular file, binary file or symlink was reported as submodule. The explicit
  branch resolver also continued after a required show-ref or
  branch --show-current read failed; a same-named tag or empty branch identity
  could then produce a false successful review.
- **Correction**: Classify current selectors from the actual worktree material
  before falling back to an uninitialized/deleted gitlink classification; keep
  historical selectors object-based. Treat failed current-branch and branch-ref
  identity reads as structured errors, and suppress quiet-probe stdout so failed
  output cannot corrupt the JSON response.
- **Evidence**: Both defects were reproduced independently in Bash and native
  PowerShell. The post-review resolver suite passed 111 tests with 2 applicable
  skips, including regular/binary/symlink gitlink replacements and failed
  identity reads.
- **Status**: Fixed and reverified; the earlier review fingerprint is obsolete.

## Native PowerShell availability and Windows limits

- **Tasks**: T01, T03, T07.
- **Evidence**: Initial official macOS archive downloads timed out. The official
  PowerShell 7.4.6 NuGet package and .NET 8.0.11 runtime subsequently downloaded
  successfully and run from the worktree's ignored .venv directory.
- **Action**: Executed the native PowerShell suites, both-host semantic command
  checks and selected historical-deletion regressions: 78 passed, 39 skipped.
- **Status**: macOS-native PowerShell verification complete. Windows-only legacy
  cases and directory-junction execution remain unexecuted on this macOS host.

## PowerShell fixture exit codes must reflect each native invocation

- **Tasks**: T01, T07.
- **Cause**: The test's Git wrapper created a script-local LASTEXITCODE variable,
  then read that stale value after a later native invocation updated the global
  variable. The wrapper reported an absent branch as present and never reached
  its checkout-failure injection. The outer harness also failed to propagate
  terminating script failures in the concurrency case.
- **Correction**: Propagate the native global exit value into the caller scope,
  use Stop error handling and explicit exit propagation, and assert an injection
  trace before asserting the checkout-failure result.
- **Evidence**: A native scope probe produced local=0/global=1 after show-ref on
  an absent ref. Both creation scenarios pass in the final supplementary run.
- **Status**: Test fixture corrected; no production change was needed for these
  two test failures.

## Directory creation requires a separate exclusive reservation in PowerShell

- **Tasks**: T01.
- **Cause**: New-Item's directory provider checks existence and then calls
  Directory.CreateDirectory; absence of -Force alone does not make that pair
  atomic against another creator.
- **Correction**: Use an owned FileMode.CreateNew marker while checking and
  creating the new destination. Preserve the pre-existing directory/branch
  and remove only the owned marker/empty failed-attempt directory.
- **Evidence**: [Official FileSystemProvider implementation](https://github.com/PowerShell/PowerShell/blob/master/src/System.Management.Automation/namespaces/FileSystemProvider.cs); native concurrency
  test passed. This is a design implementation refinement within REQ-001.
- **Status**: Implemented and verified with native PowerShell on macOS.

## Interrupted full-suite preparation is not a completed baseline

- **Task**: T07.
- **Cause**: Source and coverage refinements were required during the preparation
  run; the original process was terminated and its partial log retained.
- **Action**: Rebuilt distribution artifacts and started a final-source run.
  Rechecked the command-retirement suite separately: 46 passed.
- **Status**: Initial completed baseline: 2883 passed, 95 skipped. After the resolver follow-up repairs, the independent full suite passed with 2934 passed and 51 skipped, and rebuilt package checks passed with 18 tests. No outcome is inferred from the interrupted preparation run.

## Windows CI exposed an overlong reservation filename and implicit text decoding

- **Tasks**: T01, T05, T07.
- **Evidence**: Both Windows Python jobs in Actions run 47088111943 failed the
  existing long-feature-name case and six installed-command semantic checks.
- **Cause**: A 244-byte branch name plus the reservation filename decoration made
  a 259-byte filename component. The semantic tests read UTF-8 skill documents
  using Windows' default character encoding.
- **Correction**: Use the shorter `.creation-` reservation prefix, keeping the
  component at most 254 ASCII bytes. Read authored command documents explicitly
  as UTF-8 in the semantic tests.
- **Regression**: Added a PowerShell test that creates a maximum-length feature,
  checks its requirements file and confirms the reservation marker was removed.
  It reproduced the original filename failure on macOS before the correction.
- **Status**: Corrections prepared; native Windows and full-matrix outcomes are
  tracked against the resulting commit in PR #88.

The next Windows run (47099140285) passed the original filename and UTF-8 cases
but exposed a separate fixture limit in the new maximum-length regression: its
deep temporary repository path exceeded Git for Windows' default full-path
limit during branch creation. The fixture now enables `core.longpaths` only in
its own temporary repository, so it can exercise the filename-component limit.
Production scripts and caller Git configuration are unchanged by this fixture
correction. See the [Git for Windows long-path documentation](https://gitforwindows.org/git-cannot-create-a-file-or-directory-with-a-long-path.html).

## Default isolation must enforce the same allocation and redirect rules

- **Tasks**: T01, T07; **Requirements**: NEED-001 and CON-001.
- **Cause**: Both scripts delegate to WorkspaceManager when isolation is enabled.
  Its new-name checks covered branch/managed-workspace collisions but allowed an
  existing feature directory inherited from the baseline. Its symlink-only guards
  also missed Windows junctions before checkout and artifact publication.
- **Evidence**: Independent review reproduced directory adoption through both
  public scripts. Six independent regression cases failed before correction:
  five directory-only collisions and one redirected-I/O classification model.
  The model is not native Windows evidence.
- **Correction**: Reject existing feature paths in the invoking/primary checkout
  and selected baselines before recording a new identity. Reject reparse points
  at workspace and artifact boundaries. Preserve already managed continuation.
- **Verification**: Add helper and CLI regressions, continuation controls and two
  mandatory native Windows junction cases alongside the existing in-place case.
  Latest checks and final review results are tracked in PR #88 and external records.

## PowerShell integration-test process budget

The local full-suite hook hit the 30-second process limit in several creation
cases under high host load. The same existing-directory probe completed with the
expected denial and no writes in 34.6 seconds; an empty PowerShell startup took
9.3 seconds. The added creation integration tests now allow 120 seconds while
preserving their behavior assertions. Concurrent fixtures also terminate and
reap both owned processes after timeout. This changes test execution only.
