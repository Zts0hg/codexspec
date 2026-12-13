### P-2026-1214-0053m7-4: Split-index reads can refresh shared metadata

- claim: `GIT_OPTIONAL_LOCKS=0` alone cannot guarantee a read-only index inspection.
- type: pitfall
- scope/when: inspecting worktrees without writing or binding approval to an immutable Git metadata snapshot
- root-cause: Reading a split index can freshen the timestamp of its `sharedindex.*` file. Further reads can invalidate an observation even when no user data has changed.
- workaround: Identify a possible shared index from administrative files before any index-reading command. Retain uncertain cases. Verify both metadata timestamps and response stability in a disposable checkout.
- lesson: Check side effects on supporting files as well as on the main index.
- evidence.facts: After `git update-index --split-index` in a disposable linked worktree, each of two otherwise read-only observations changed the shared file timestamps. The two returned snapshot digests differed even with optional locks disabled.
- evidence.state: Reproduced with Apple Git 2.39.5 in isolated repositories for feature 2026-1214-0053m7.
- provenance: automatic distill during verification of 2026-1214-0053m7-feature-cleanup, 2026-12-14, derivation: inferred, confidence: high
- status: candidate
