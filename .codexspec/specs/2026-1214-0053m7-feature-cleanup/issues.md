# Implementation issues

## Git fixture timeout during T03

- **Task**: T03, scenarios S4b and S7.
- **Error**: The new test driver stopped two inspections at 45 seconds under high host load. That was shorter than even one Git subprocess's 180-second limit.
- **Attempted**: Inspected both tracebacks and timed the original preserved S4b fixture. Its 14 read-only Git calls completed in 5.2 seconds after the load subsided. The result preserved both indexes. Matched the shared Git fixture policy by letting the helper manage its own Git deadlines.
- **Status**: Resolved. All 27 cache and local Git tests passed together, including these two cases.

## Shared heading level during T08

- **Task**: T08, scenario S2a.
- **Error**: Markdown lint reported a jump from level two to level four in the implementation instructions. A regression check reproduced the misplaced heading in rendered output.
- **Attempted**: Gave each caller its own heading and kept the shared protocol in one fragment. Regenerated the public templates and both host installations.
- **Status**: Resolved. The heading test, Markdown lint, and the installation checks passed.

## Verification findings during T09

- **Task**: T09, scenarios S1, S3, S5a, S5b, S7, S8, S12b, S14a, S14b and S15b.
- **Error**: Reproductions showed that whole result and ledger directories could look like old clones. A changed status or a reused directory number could authorize the wrong cleanup. Three of four simultaneous reservations hit a busy lock. The first Windows compatibility probes rejected a valid lock and failed on an unavailable mount check.
- **Resolution**: Excluded control directories from clone detection. Validate clone structure, result versions and both ledger reference forms. A private marker and separate verifiable receipts distinguish active, retained and released work. Only lifecycle calls retry lock contention. Manual mutations stop on contention. Directory and handle identities are compared within each source on Windows. Mount checks use the portable API.
- **Error**: Additional fixtures exposed private Git metadata, dependent symbolic refs, unknown workspace fields, an unowned installer destination and falsely merged history from local grafts.
- **Resolution**: Preserve those uncertain targets. Refuse the installation collision before writes, bind approvals to their operations and use the original commit graph for history checks and integration. All new destructive tests use temporary repositories.

## First full-suite run during T09

- **Error**: Three tests failed alongside 3,105 passes and 102 skips. The cleanup template omitted the established independent document language. Two installed `review-context.sh --uncommitted` invocations exceeded the existing 30-second test deadline.
- **Resolution**: Restored both language controls and their independent fallbacks in the command source and regenerated all copies. Apple Git 2.39.5 provided the same Git executable through `xcrun --find git` without the per-invocation system launcher. Both unmodified installation tests passed separately with that executable in 18.67 and 15.85 seconds. These are local timings under variable host load. No timeout or assertion changed. All 72 focused tests then passed, including all three former failures.

## Resolver timeout during the first post-repair suite

- **Task**: T09, verification after the first complete review.
- **Error**: Five methods (S607, S609, S611, S612 and S613) recorded 12 failures, including subtests. Every failure was an invocation of `review-context.sh` exceeding the existing 15-second limit. All 117 cleanup tests passed in this run.
- **Investigation**: The resolver, its fixture, the runner and the Git environment support matched the starting commit. The host reported a five-minute load average over 200 around the failures. A second run of the five unmodified methods took 51.69 seconds in total. All five and their 24 subtests passed.
- **Subsequent check**: The second two-worker run selected exactly the same 3,283 cases. S607 and both installation modes exceeded their 15 and 30 second resolver timeouts, respectively. All other results were green or skipped. The next run scheduled failures first with a single worker to reduce contention.
- **Resolution**: Kept the timeouts and assertions intact. The [implementation record](implementation.md) reports the subsequent full-suite result.
