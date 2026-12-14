### P-2026-1214-0053m7-6: Older Git advertisements can hide symbolic branch targets

- claim: An advertised branch name and matching object ID do not prove which receiving ref a deletion will change.
- type: pitfall
- scope/when: checking receiving ref identity before a targeted push or deletion
- root-cause: An older Git transport can expose a non-HEAD symbolic branch as an ordinary object ID even with `ls-remote --symref`. A lease compares that ID. The receiver can follow the symbolic ref and delete its target while leaving a dangling alias.
- workaround: On an accessible receiver, verify the exact destination directly, including symbolic dependencies. For a network query, require evidence of negotiated symbolic-ref reporting and check advertised users across all namespaces. Restricting the listing to HEAD and branches can hide a symbolic tag or note even under v2. Reject ambiguous destinations. Recheck before writing. Use a disposable bare repository with both a direct branch and an alias under different protocol versions. Compare the actual refs on both ends, including dangling symbolic names.
- lesson: Check the effective protocol and the receiving ref identity separately from object freshness and the local tracking update described in [[P-2026-1214-0053m7-5]].
- evidence.facts: In a local Git 2.39.5 fixture, protocol v2 reported the symbolic branch and its target. Protocol v0 exposed only the shared commit for the two branch names. A leased deletion under v0 removed the target and left the requested symbolic name on disk. A separate v2 fixture advertised a dependent symbolic tag and a note in an unrestricted listing. Both were absent from the branch-only listing and became dangling after deletion.
- evidence.state: Reproduced in disposable local repositories during feature 2026-1214-0053m7. No external service was involved.
- provenance: automatic distill during verification of 2026-1214-0053m7-feature-cleanup, 2026-12-14, derivation: inferred, confidence: high
- status: candidate
- consolidation: candidate; cluster: git-symbolic-ref-dependencies
