### P-2026-1214-0053m7-5: Remote deletion can follow a local tracking alias

- claim: An exact lease for a remote branch does not constrain the local tracking update that follows a named push.
- type: pitfall
- scope/when: authorizing operations on particular remote refs while protecting unrelated local refs
- root-cause: Git can update the local tracking ref through a symbolic reference and remove its target as part of a successful remote deletion. A direct tracking ref may also be the last local reference to unmerged history after the server moves the branch.
- workaround: Check the effective fetch mapping and tracking ref identity before observation and execution. Retain symbolic or ambiguous destinations. When the push also prunes a tracking ref, compare its current tip with the history retained on the server. An unchanged stale tracking tip can still be lost. Use a local bare fixture and compare all local refs and tags before and after the operation.
- lesson: Check both repositories for side effects of a named push. A mapped client ref can itself supply another checkout's fetch. With no mapping, a reader of the untouched client name can coexist with the deletion. A reader of the receiving branch still depends on it.
- evidence.facts: A disposable repository mapped its feature tracking ref to an unrelated local branch via a symbolic ref. The leased deletion succeeded at the bare destination and removed that unrelated local branch. In a second fixture the server tip was merged. Deletion also removed the only direct tracking ref to a different commit and its local reflog. Without a matching fetch mapping, Git kept the tracking ref. In subsequent fixtures a pull from a local tracking ref failed after deletion, even when its user had a different remote name. With no mapping, the local symbolic and upstream readers retained their original targets.
- evidence.state: Reproduced with Apple Git 2.39.5 in isolated repositories for feature 2026-1214-0053m7. The 102-case selection in `tests/test_cleanup_git.py` includes mapped and unmapped sources, independent repositories and observations renewed after changes.
- provenance: automatic distill during verification of 2026-1214-0053m7-feature-cleanup, 2026-12-14, extended 2026-12-15, derivation: inferred, confidence: high
- status: candidate
- consolidation: candidate; cluster: git-symbolic-ref-dependencies
