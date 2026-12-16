### P-2026-1214-0053m7-14: Reflogs can be the last record of a commit

- claim: A clean checkout or a fully merged branch can hold the only recovery reference to a different commit.
- type: pitfall
- scope/when: retiring Git worktrees, registrations, branches or tracking refs after checking current tips
- root-cause: Moving a branch back, leaving a detached HEAD or fetching without a tracking destination can leave a commit discoverable only through a log, `ORIG_HEAD` or `FETCH_HEAD`. Git can remove those records with a worktree or ref. The object may still exist until garbage collection.
- workaround: Inspect both the old and new object IDs in affected logs and all private recovery pointers. Check reachability from retained references in the same repository. Account for a named push's local effects as described in [[P-2026-1214-0053m7-5]]. Repeat the check when applying an approval. Keep unverified history and identify the commits needing preservation.
- lesson: Verify actual recovery paths. A known object ID can still resolve after every recorded way to discover it has disappeared.
- evidence.facts: Temporary repositories lost earlier history during checkout, registration, branch, tracking and accessible receiver removal. A separate branch containing the old commit preserved it. Removing that branch after inspection invalidated the protection.
- evidence.state: In `tests/test_cleanup_git.py`, 17 cases reproduced unprotected removals or eligibility and eight controls passed. The corrected 38-case selection passed on macOS, including late changes and malformed logs.
- provenance: automatic distill during verification of 2026-1214-0053m7-feature-cleanup, 2026-12-15, derivation: inferred, confidence: high
- status: candidate
