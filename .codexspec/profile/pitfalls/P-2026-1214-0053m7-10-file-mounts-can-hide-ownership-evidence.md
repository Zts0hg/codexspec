### P-2026-1214-0053m7-10: A mount can hide ownership or usage evidence

- claim: An individually mounted file can replace evidence of ownership. A mounted directory can hide the only evidence of an active reader.
- type: pitfall
- scope/when: checking files or directory trees for ownership, activity or authorized destinations across platforms
- root-cause: A file bind mount can preserve the observed device, regular-file type and single link count. Checking only the enclosing directory can miss replacement of the one record that proves an active consumer still needs an item.
- workaround: Check the available mount table for the file and its relevant ancestors before reading or writing. Reject a mounted dependency record as uncertain and repeat the check when using the approval. When a mount table is unavailable, check the device and `os.path.ismount` before descending into each relevant directory, including nested registration and reference directories. Keep the redirect checks in [[P-2026-1214-0053m7-2]].
- lesson: A later traversal can prevent a deletion without preventing an earlier read from a different owner.
- evidence.facts: A simulated mounted ledger containing unrelated or completed JSON left the same history deletion grant valid. A mounted envelope, clone configuration or HEAD was opened before a later tree check blocked the operation. Instrumented file and Git reads verify early refusal. With only a directory mount signal, a replacement worktree administration directory concealed a resolving `ORIG_HEAD` until the removal broke it.
- evidence.state: Reproduced by substituting mount table observations in temporary repositories. The 48-case cache selection passed after the checks moved before reads. An 88-case follow-up included portable directory checks and unmounted controls. No privileged filesystem mount was performed.
- provenance: automatic distill during verification of 2026-1214-0053m7-feature-cleanup, 2026-12-15, derivation: inferred, confidence: high
- status: candidate
