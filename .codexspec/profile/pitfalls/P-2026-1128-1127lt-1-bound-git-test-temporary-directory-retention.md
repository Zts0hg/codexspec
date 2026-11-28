### P-2026-1128-1127lt-1: Bound temporary repository retention during Git-heavy tests

- claim: Check free space and bound pytest temporary-directory retention before large Git-heavy test runs on a nearly full volume.
- type: pitfall
- scope/when: running pytest suites that create temporary Git repositories or worktrees, particularly parallel runs on a volume with little free space
- root-cause: Temporary repositories consume filesystem blocks and metadata. Retaining many completed or interrupted test directories on a nearly full volume can prevent both fixture creation and ordinary Git lock/ref writes. The resulting Git errors can resemble a commit or locking defect even though the underlying failure is storage exhaustion.
- workaround: Inspect the complete error and available space. Stop the relevant workers, remove only temporary repositories whose ownership by the current session is established, and retain diagnostic logs. Where supported, use a unique disposable --basetemp outside checkouts with -o tmp_path_retention_policy=failed so successful cases release their directories promptly. Rerun the affected cases and then the required full checks; do not change commit logic to suppress a resource failure.
- lesson: Establish resource failures from concrete operating-system evidence before changing application logic, and give large temporary-repository test runs an explicit retention policy.
- evidence.facts: "OSError: [Errno 28] No space left on device"; "Unable to create .../.git/index.lock: No space left on device"; df reported approximately 48 MiB available; removing only session-owned synthetic test repositories restored approximately 293 MiB.
- evidence.state: On 2026-11-28, the installed-helper codex snapshot/commit case and direct commit-msg hook-environment case both passed after that cleanup, without a source change for the storage failure (2 passed in 25.03s). This verifies the local recovery, not completion of the whole feature or a full-suite result.
- provenance: distill @implement-tasks ambient capture, 2026-11-28, source feature 2026-1128-1127lt, derivation: inferred, confidence: high
- status: candidate
