### P-2026-1211-0244vb-5: File identities can be recycled after close

- claim: A device/inode pair does not prove ownership across closing and recreating a file; filesystem time fields may also repeat.
- type: pitfall
- scope/when: a file-based writer reservation must close its handle before publication or cleanup, especially cross-platform Git index finalization
- root-cause: Filesystems reuse retired inode numbers. A new foreign file can have the old device/inode pair immediately after unlink/recreation; coarse time observations can repeat too. An identity-only guard can publish foreign bytes as its own payload or delete the other writer's reservation.
- workaround: Keep a random ownership marker in the reservation separate from the data being published. Validate both marker and file identity before publication and cleanup, fail closed on unknown ownership, and atomically publish a separately validated candidate on the same filesystem. Preserve data flushing and file permissions. Retain real Git, native filesystem replacement and interrupted-publication recovery controls; add a deterministic observation control without removing the original assertions.
- lesson: Resource identity is scoped to an object lifetime, not a permanent ownership token. Establish the ownership proof that remains valid across the required close boundary.
- evidence.facts: Actual Linux/Python 3.11 Actions failed test_replaced_index_lock_preserves_foreign_bytes_and_recovers at feature head 2f0235b. A Linux filesystem probe recycled the identity in 1,000/1,000 attempts, with repeated example timestamps. Three real-Git trials deliberately allocated the recycled inode: the old helper reported committed while replacing the original index and losing the foreign lock. The corrected helper preserved text, empty and valid-index foreign payloads, then recovered without duplicate commits and retained staged/working README bytes. All 71 distill commit tests passed.
- evidence.state: Feature 2026-1211-0244vb, 2026-12-11. The native diagnostic used cached Linux/Python 3.15.2 and Git 2.54.1; it does not substitute for the required Python 3.11/3.12 Actions matrix. Source and two normally initialized helper copies have SHA-256 b2f030e839e4252a3557f38df5b154425f3a37cd40af64281634694ccf2ccf02. Full current-source gates and independent review were pending at capture.
- provenance: distill @implement-tasks, 2026-12-11, source feature 2026-1211-0244vb, derivation: inferred, confidence: high
- status: candidate
- consolidation: candidate; cluster: filesystem-identity-observations
