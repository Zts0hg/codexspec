### P-2026-1214-0053m7-10: A file mount can hide ownership evidence

- claim: A trusted parent directory can contain an individually mounted file whose contents must not be used to authorize an operation.
- type: pitfall
- scope/when: using file-based ownership, activity or destination checks on systems that can mount an individual file
- root-cause: A file bind mount can preserve the observed device, regular-file type and single link count. Checking only the enclosing directory can miss replacement of the one record that proves an active consumer still needs an item.
- workaround: Check the available mount table for the file and its relevant ancestors before reading or writing. Reject a mounted dependency record as uncertain and repeat the check when using the approval. Keep the portable and redirect checks in [[P-2026-1214-0053m7-2]].
- lesson: A later traversal can prevent a deletion without preventing an earlier read from a different owner.
- evidence.facts: A simulated mounted ledger containing unrelated or completed JSON left the same history deletion grant valid. A mounted envelope, clone configuration or HEAD was opened before a later tree check blocked the operation. Instrumented file and Git reads verify early refusal.
- evidence.state: Reproduced by substituting mount table observations in temporary repositories. The 48-case cache selection passed after the checks moved before reads. No privileged filesystem mount was performed.
- provenance: automatic distill during verification of 2026-1214-0053m7-feature-cleanup, 2026-12-15, derivation: inferred, confidence: high
- status: candidate
